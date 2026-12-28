"""Ordinary E32 connection form over existing HA entry and native operations."""
from __future__ import annotations

import asyncio
import logging

import probatio as vol
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import selector

from .const import DOMAIN
from .controller_link import (
    ControllerClient, ControllerLinkError, ControllerProvisioningError,
    controller_address, async_prepare_controller_link, async_provision_controller,
)
from . import controller_pin, hub_mqtt
from .controller_security import with_pin
from .controller_connection import (async_synchronise_controller_plan, async_wait_room_plan_link, pairing_attempt,
                                    pairing_phase)
from .e32_backup import PASSPHRASE as BACKUP_PASSPHRASE, new_passphrase
from .e32_link import (async_check_room_plan_firmware, async_prepare_room_plan_link, async_provision_room_plan,
                       legacy_zones, remove_legacy_room_devices, without_legacy_rooms)
from .native_plan import native_entry_state
from .native_provisioning import SOURCE_OPTION, source_selection
from .product import configuration_snapshot, commit_configuration, is_product
from .v1_model import CONF_ENABLED, MODE_SHADOW, integration_mode

CONTROLLER_ADDRESS = "controller_address"
CONTROLLER_PASSWORD = "controller_password"
CONTROLLER_ID = "controller_id"
_LOGGER = logging.getLogger(__name__)


def _private_guard(hass, entry, before):
    if (hass.config_entries.async_get_entry(entry.entry_id) is not entry
            or native_entry_state(entry) != before):
        raise ControllerLinkError("setup_changed")


def _check_installation(hass, entry):
    """Checks shared by both connection routes, before any E32 contact."""
    from . import (_selected_graph_data_profile, _selected_graph_controller_source,
                   _selected_controller_policy_source_profile, _NATIVE_PLAN_SOURCE_PROFILES)
    from .product import ha_version_supported
    if not ha_version_supported(hass):
        raise ControllerLinkError("controller_ha_version_unsupported")
    if not is_product(entry) or integration_mode(entry) != MODE_SHADOW:
        raise ControllerLinkError("controller_room_configuration_invalid")
    if (any(p.policy.entry_unique_id == entry.unique_id for p in _NATIVE_PLAN_SOURCE_PROFILES)
            or _selected_graph_data_profile(entry) is not None
            or _selected_graph_controller_source(entry) is not None
            or _selected_controller_policy_source_profile(entry) is not None):
        # A source built into this copy of the integration names this installation (a released integration has none):
        # its own sentence, not the one about a Hub of another installation (HA-LINK-1).
        raise ControllerLinkError("controller_built_in_source")


# HA-LINK-1: Hub connection meets a device that is not the one this installation used (another controller_id).
# L1: it holds this installation's settings (its adapter id and MQTT base): one question, then the normal link.
# L2: it is not linked to an Emthera installation: the window offers the restore steps. L3: refused, nothing changed.
SAME_SETTINGS, NOT_LINKED = "same_settings", "not_linked"


class AnotherHub(ControllerProvisioningError):
    """Not a failure: the device is another Hub than this installation used; the window asks the user (L1, L2).

    Raised before anything is sent to the device or saved, so the running link is left as it was."""

    def __init__(self, road, identity):
        super().__init__("controller_other_hub" if road == SAME_SETTINGS else "controller_new_hub",
                         device_may_have_changed=False)
        self.road, self.identity = road, identity


def another_hub_road(hass, entry, mqtt, identity, address):
    """The road for a device with another id than this installation's: SAME_SETTINGS (L1) or NOT_LINKED (L2).

    Raises the L3 refusal: the device (its id or address) is another installation's in this Home Assistant
    (controller_hub_of_other_entry), or its Home Assistant link is another installation's (controller_source_conflict).
    Reads only what the device sent; no I/O.
    """
    from .const import CONF_TOPIC_PREFIX
    from .e32_backup import entry_holding
    from .e32_link import CONTROLLER, _adapter
    if type(identity) is not str or CONTROLLER.fullmatch(identity) is None:
        raise ControllerLinkError("controller_update_required")  # firmware that names no device id
    if entry_holding(hass, entry, identity, address):
        raise ControllerLinkError("controller_hub_of_other_entry")
    adapter, own = mqtt.get("adapter_id"), _adapter(entry)
    if (type(adapter) is str and adapter and adapter == own
            and mqtt.get("base") == entry.data.get(CONF_TOPIC_PREFIX)):
        return SAME_SETTINGS
    if mqtt.get("modern_shadow") is not True or type(adapter) is not str or not adapter:
        return NOT_LINKED  # also a Hub whose link was switched off: the restore shows what it replaces
    if adapter == own:
        raise ControllerLinkError("controller_hub_other_base")  # this installation's link under another MQTT base
    raise ControllerLinkError("controller_source_conflict")


def shown_address(address):
    """The Hub's address as a question shows it: without its scheme, so Home Assistant's dialog shows plain text and
    not a link (a link there is 16 px high, HA-LINK-1 S7); the question is about which Hub, not about opening it."""
    for scheme in ("https://", "http://"):
        if address.startswith(scheme):
            address = address[len(scheme):]
    return address.rstrip("/")


async def async_date_words(hass, moment):
    """A date a user reads (HA-LINK-1 M3): in Home Assistant's time zone and language, "1 December 2026, 20:36" /
    "1 december 2026, 20:36" (the same order in both languages); the month names are the integration's own catalogue
    (selector.date_text)."""
    from homeassistant.util import dt as dt_util
    from .options_navigation import async_flow_texts
    texts = await async_flow_texts(hass, "date_text")
    local = dt_util.as_local(moment)
    return f"{local.day} {texts[f'month_{local.month}']} {local.year}, {local:%H:%M}"


def _resume_link(hass, entry, paused):
    """Switch the link back on after a failed or cancelled attempt that switched it off.

    Only while the entry is still exactly as this attempt left it (paused: the
    private states this attempt produced after switching it off), so a change
    made meanwhile is never overwritten. The entry's update listener restarts
    the link.
    """
    if (not paused or hass.config_entries.async_get_entry(entry.entry_id) is not entry
            or native_entry_state(entry) not in paused or entry.options.get(CONF_ENABLED, False)):
        return
    try:
        commit_configuration(hass, entry, configuration_snapshot(entry),
                             options={**entry.options, CONF_ENABLED: True})
    except ValueError:
        _LOGGER.warning("Hub connection attempt failed; the previous link could not be switched on again")


def _room_plan_linked(entry):
    """Linked to the E32 room plan before: a stored E32, no native room profile, no older HA rooms."""
    return (entry.data.get(CONTROLLER_ID) is not None and SOURCE_OPTION not in entry.options
            and not legacy_zones(entry))


async def async_connect_installation(hass, entry, address, password, *, confirmed_hub=None, broker=None):
    """One explicit configure/apply operation; never a physical qualification.

    Without older Home Assistant rooms (zone subentries) this links the E32 room
    plan only (async_link_room_plan; confirmed_hub: HA-LINK-1's L1; broker: the
    MQTT broker and login to put on the Hub, WP2). Installations that still have
    such rooms keep the native room-profile route below (it takes no MQTT login);
    another device than the stored one is refused there (controller_other_hub_old_rooms).
    """
    from homeassistant.config_entries import ConfigEntryState

    _check_installation(hass, entry)
    if not legacy_zones(entry):
        return await async_link_room_plan(hass, entry, address, password, confirmed_hub=confirmed_hub, broker=broker)
    if broker is not None:
        raise ControllerLinkError("controller_room_configuration_invalid")
    address = controller_address(address)
    before_private = native_entry_state(entry)
    committed_private = None
    expected = None
    source = None
    device_changed = False
    paused = None  # the entry's private state once this attempt switched the running link off
    provisioning = False  # from here on the E32 may change (a lost answer, or a cancel)
    try:
        async with ControllerClient(address) as client:
            # A bad password or old firmware must not pause a working runtime.
            await client.async_login(password)
            _private_guard(hass, entry, before_private)
            device, _ = await client.async_read("/config/device")
            _private_guard(hass, entry, before_private)
            if type(device.get("mqtt")) is not dict:
                raise ControllerLinkError("controller_response_invalid")
            identity = device["mqtt"].get("native_source_device_id")
            if entry.data.get(CONTROLLER_ID) not in (None, identity):
                # HA-LINK-1 (D3): the older Home Assistant rooms belong to the previous device; another Hub cannot take
                # them over. Never another installation's Hub either.
                from .e32_backup import entry_holding
                raise ControllerLinkError("controller_hub_of_other_entry" if entry_holding(hass, entry, identity, address)
                                          else "controller_other_hub_old_rooms")
            state = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
            runtime = state.get("v1_runtime")
            # The saved switch first, then the running link: a cancel or a changed
            # entry in between never leaves a stopped link while the options say on.
            if entry.options.get(CONF_ENABLED, False):
                commit_configuration(hass, entry, configuration_snapshot(entry),
                    options={**entry.options, CONF_ENABLED: False})
                before_private = paused = native_entry_state(entry)
            if runtime is not None and runtime.enabled:
                await runtime.async_stop()
                _private_guard(hass, entry, before_private)
            plan = await async_prepare_controller_link(hass, entry, client)
            _private_guard(hass, entry, before_private)
            provisioning = True
            await async_provision_controller(hass, entry, client, plan, password)
            device_changed = not plan.settings_unchanged or plan.needs_reboot
            _private_guard(hass, entry, plan.private_entry_state)
            source = plan.source
        # Credentials belong to the normal HA ConfigEntry, not a second store.
        # Cookies/CSRF/readback tags were closed above and are never persisted.
        _private_guard(hass, entry, plan.private_entry_state)
        needs_reload = entry.state is not ConfigEntryState.LOADED
        commit_configuration(hass, entry, plan.before,
            data=with_pin({**entry.data, CONTROLLER_ADDRESS: address, CONTROLLER_PASSWORD: password,
                           CONTROLLER_ID: source.policy.controller_id, BACKUP_PASSPHRASE: new_passphrase(entry)},
                          address),
            options={**entry.options, SOURCE_OPTION: source_selection(source), CONF_ENABLED: True})
        expected = configuration_snapshot(entry)
        committed_private = native_entry_state(entry)
        # The rooms are the E32 plan from now on: Home Assistant caches which
        # subentry buttons an entry has, so drop that cache and the older
        # "Add room" button goes at once, not only after a restart.
        if hasattr(entry, "_supported_subentry_types"):
            object.__setattr__(entry, "_supported_subentry_types", None)
        if needs_reload:
            # A previously failed/unloaded entry has no integration listener.
            # Loaded entries use their one existing update listener instead.
            await hass.config_entries.async_reload(entry.entry_id)
            _private_guard(hass, entry, committed_private)
        result = await async_synchronise_controller_plan(hass, entry, source, expected,
                                                        private_expected=committed_private)
        _private_guard(hass, entry, committed_private)
        result["admin_logout_confirmed"] = client.logout_confirmed
        return result
    except BaseException as error:
        # Cancellation/uncertain apply never restores an old ready state. Stop
        # only this operation's still-exact owner, preserving saved intent.
        if (committed_private is not None
                and hass.config_entries.async_get_entry(entry.entry_id) is entry
                and native_entry_state(entry) == committed_private):
            state = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
            runtime = state.get("v1_runtime")
            if native_entry_state(entry) == committed_private:
                commit_configuration(hass, entry, expected,
                    options={**entry.options, CONF_ENABLED: False})
            if (runtime is not None and getattr(runtime, "native_plan_source", None) == source
                    and runtime.enabled):
                try:
                    async with asyncio.timeout(10):
                        await runtime.async_stop()
                except Exception:
                    # The saved owner is already disabled. Do not replace the
                    # original failure with a transport exception or its details.
                    _LOGGER.warning("Hub connection cleanup unconfirmed; saved connection disabled")
        elif not (device_changed or getattr(error, "device_may_have_changed",
                                            provisioning and not isinstance(error, ControllerLinkError))):
            # Nothing reached the E32 and nothing was saved: the link that ran
            # before this attempt runs again. After a possible E32 change (also a
            # cancel while provisioning) the saved connection stays off (fail
            # closed) until a new Connect E32.
            _resume_link(hass, entry, {paused} if paused is not None else None)
        if isinstance(error, asyncio.CancelledError):
            raise
        if isinstance(error, ControllerProvisioningError):
            raise
        code = str(error) if isinstance(error, ControllerLinkError) else "controller_connection_failed"
        raise ControllerProvisioningError(code, device_may_have_changed=device_changed) from None


def room_plan_link_state(entry):
    """What the room plan link saved and its wait depends on: the entry, its MQTT prefix and adapter, the Hub's
    address, password, id and key, the link switched on, no native room profile, no older rooms.

    WP2 (1.4.10): the wait for the Hub's first report guarded the whole entry, and that first report makes the entry
    store a one-time option at once (e32_setting_device TWO_ROLES_DONE): the very first pairing stopped halfway
    (setup_changed) and the second one worked. A change of anything else is not this link's conflict.
    """
    from .const import CONF_TOPIC_PREFIX
    from .e32_link import _adapter
    data = entry.data
    return (entry.entry_id, entry.unique_id, data.get(CONF_TOPIC_PREFIX), _adapter(entry),
            data.get(CONTROLLER_ADDRESS), data.get(CONTROLLER_PASSWORD), data.get(CONTROLLER_ID),
            data.get(controller_pin.PIN_KEY), entry.options.get(CONF_ENABLED), SOURCE_OPTION in entry.options,
            bool(legacy_zones(entry)))


def room_plan_link_guard(hass, entry, own):
    """setup_changed when the entry is gone or what the room plan link saved (``own``) changed."""
    if hass.config_entries.async_get_entry(entry.entry_id) is not entry or room_plan_link_state(entry) != own:
        raise ControllerLinkError("setup_changed")


def hub_reports(hass, entry):
    """This installation is linked to its Hub and Home Assistant heard that Hub over MQTT in this run: its availability,
    heartbeat or heating state arrived (live, or as the broker keeps it, also when the Hub is off now).

    WP2 round 2 (R1): Home Assistant never changes the MQTT settings of such a Hub; that stays on the Hub's own page.
    Only a first pairing, or a Hub without working MQTT (no broker set, or never heard), gets them from the form.
    """
    if entry.data.get(CONTROLLER_ID) is None:
        return False
    hub = hass.data.get(DOMAIN, {}).get(entry.entry_id, {}).get("heating_hub")
    return hub is not None and (hub.online is not None or hub.heartbeat_received is not None
                                or hub.heating is not None or hub.status is not None)


async def async_link_room_plan(hass, entry, address, password, *, remove_legacy_rooms=False,
                               confirmed_migration=None, confirmed_hub=None, broker=None):
    """Connect the E32 room plan, without (or after removing) older Home Assistant rooms.

    Same order as the native route: log in, stop this entry's own link, read and
    check the E32, save and restart once, store the address and password, then
    wait for the E32's heating report over MQTT. With remove_legacy_rooms the
    older Home Assistant rooms (and only this entry's devices of them) are
    removed in one save after the E32 checks passed and before the E32 is
    changed; a later Connect E32 then finishes any interrupted link.

    Before that removal, E32 rooms that use an entity of an older room are moved
    to the entity it was built on (legacy_room_migration): the E32 plan is
    written first (revision checked); when that write fails nothing is removed.
    confirmed_migration is the outcome the user confirmed (Migration.signature());
    a different one stops with legacy_rooms_plan_changed. Afterwards the older
    room's thermostat is handed over to the E32 room's thermostat.

    Another device than the stored one (HA-LINK-1) stops before any change with AnotherHub (L1, L2) or the L3
    refusal. confirmed_hub is the id the user said yes to in L1: only that device, and only while it still holds
    this installation's settings, is linked; the save then stores its id, address, password and key pin.

    broker (WP2, 1.4.10; hub_mqtt.HubBroker): the MQTT broker and login saved on the Hub with the link. Without it
    the Hub keeps its own MQTT settings and needs a complete login of its own (controller_broker_setup_required).
    This installation's own Hub that reports (hub_reports) and holds a complete login never gets one: refused with
    controller_mqtt_working before any change (R1; the form shows no MQTT fields for it).

    Nothing changes before the E32 is known to run firmware that confirms the
    link (beta.19, async_check_room_plan_firmware). This link grants no control
    authority (no native room profile), so a failure never leaves the entry's
    link switched off: before the save the previous link runs again, after it
    the new link keeps running.
    """
    from homeassistant.config_entries import ConfigEntryState
    from .native_provisioning import SOURCE_OPTION
    _check_installation(hass, entry)
    if legacy_zones(entry) and not remove_legacy_rooms:
        raise ControllerLinkError("controller_room_configuration_invalid")
    address = controller_address(address)
    before_private = native_entry_state(entry)
    committed_private = expected = None
    device_changed = False
    # Where switching the link (back) on is right after a failure: the state this
    # attempt paused it in, or (an entry already linked to the room plan whose
    # link an older release left off) the state it started in. A user cannot
    # switch the link off for such an entry (product entries have no shadow
    # switch in their options; only Connect E32 and the native-profile edits,
    # which keep a native profile, change it), so "off" there is always a
    # left-over of a failed link (test_room_plan_link_recovery).
    paused = {before_private} if not entry.options.get(CONF_ENABLED, False) and _room_plan_linked(entry) else set()

    def own_change():
        """Remember the entry state after one of this attempt's own changes (resume target)."""
        if paused:
            paused.add(native_entry_state(entry))
    try:
        async with ControllerClient(address) as client:
            await client.async_login(password)
            _private_guard(hass, entry, before_private)
            device, _ = await client.async_read("/config/device")
            _private_guard(hass, entry, before_private)
            if type(device.get("mqtt")) is not dict:
                raise ControllerLinkError("controller_response_invalid")
            identity = device["mqtt"].get("native_source_device_id")
            moving = entry.data.get(CONTROLLER_ID) not in (None, identity)
            if moving:
                road = another_hub_road(hass, entry, device["mqtt"], identity, address)
                if remove_legacy_rooms:
                    # Removing the older rooms runs against the stored device only (D3): never a move.
                    raise ControllerLinkError("controller_other_hub_old_rooms")
                if road != SAME_SETTINGS or identity != confirmed_hub:
                    raise AnotherHub(road, identity)
            from .e32_link import async_read_hub_status, has_broker_login, mqtt_left_alone
            if broker is not None and not moving and hub_reports(hass, entry) and has_broker_login(device["mqtt"]):
                # WP2 round 2 (R1): its MQTT works, or worked; changing it stays on the Hub's own page.
                raise ControllerLinkError("controller_mqtt_working")
            if broker is not None:
                # WP2 round 3 (S1): the Hub's own word, asked here too so a refusal comes before the running link is
                # paused; room_plan_link applies the same rule at the save (also to a Hub that connects meanwhile).
                if mqtt_left_alone(device["mqtt"], await async_read_hub_status(client)):
                    raise ControllerLinkError("controller_mqtt_connected")
                _private_guard(hass, entry, before_private)
            # Firmware before beta.19 never confirms this link: stop before any change.
            await async_check_room_plan_firmware(hass, entry, client)
            _private_guard(hass, entry, before_private)
            migration = None
            if remove_legacy_rooms and legacy_zones(entry):
                # The E32 rooms first: when this write fails, everything (also the
                # running link) stays as it was and nothing is removed.
                from . import legacy_room_migration as migrate
                migration, _ = await migrate.async_write_migration(
                    hass, entry, client, legacy_zones(entry), confirmed_migration)
                _private_guard(hass, entry, before_private)
            state = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
            runtime = state.get("v1_runtime")
            # The saved switch first, then the running link (see the native route).
            if entry.options.get(CONF_ENABLED, False):
                commit_configuration(hass, entry, configuration_snapshot(entry),
                    options={**entry.options, CONF_ENABLED: False})
                before_private = native_entry_state(entry)
                paused.add(before_private)
            if runtime is not None and runtime.enabled:
                await runtime.async_stop()
                _private_guard(hass, entry, before_private)
            plan = await async_prepare_room_plan_link(hass, entry, client, broker=broker)
            _private_guard(hass, entry, before_private)
            if moving and plan.controller_id != identity:
                raise ControllerLinkError("controller_settings_changed")  # L1: never another device than the one confirmed
            if migration is not None and legacy_zones(entry):
                handover = migrate.capture_handover(hass, entry, migration)
                changes, removed = without_legacy_rooms(entry)
                commit_configuration(hass, entry, plan.before, **changes)
                own_change()  # a cancel from here on still switches the link on again
                remove_legacy_room_devices(hass, entry, removed)
                await migrate.async_apply_handover(hass, entry, handover)
                own_change()
                migrate.note_rooms_without_source(hass, entry, migration)
                plan = await async_prepare_room_plan_link(hass, entry, client, broker=broker)
                before_private = plan.private_entry_state
                own_change()
            await async_provision_room_plan(hass, entry, client, plan, password)
            device_changed = not plan.settings_unchanged or plan.needs_reboot
            _private_guard(hass, entry, plan.private_entry_state)
        needs_reload = entry.state is not ConfigEntryState.LOADED
        # 1.4.5: the E32's MQTT base before this link, when its old firmware could have left discovery entities
        # under it (legacy_discovery.py); a later Connect E32 keeps the record.
        from .const import CONF_TOPIC_PREFIX
        from .legacy_discovery import LEGACY_BASE, async_retire_after_link, pre_link_base
        old_base = pre_link_base(plan.observed_settings, entry.data[CONF_TOPIC_PREFIX])
        commit_configuration(hass, entry, plan.before,
            data=with_pin({**entry.data, CONTROLLER_ADDRESS: address, CONTROLLER_PASSWORD: password,
                           CONTROLLER_ID: plan.controller_id, BACKUP_PASSPHRASE: new_passphrase(entry),
                           **({LEGACY_BASE: old_base} if old_base else {})}, address),
            options={**{k: v for k, v in entry.options.items() if k != SOURCE_OPTION}, CONF_ENABLED: True})
        expected = configuration_snapshot(entry)
        committed_private = native_entry_state(entry)
        # WP2 (1.4.10): from here on only what this link saved is guarded; the Hub's first report makes the entry
        # store a one-time option at once, which stopped the very first pairing halfway (room_plan_link_state).
        own = room_plan_link_state(entry)
        if moving:
            # L1, as the restore flow's adopt: a password the previous device refused never blocks the new Hub.
            from .e32_access import clear_rejected
            clear_rejected(hass, entry)
        # The rooms are the E32 room plan: drop HA's cached subentry buttons.
        if hasattr(entry, "_supported_subentry_types"):
            object.__setattr__(entry, "_supported_subentry_types", None)
        if needs_reload:
            await hass.config_entries.async_reload(entry.entry_id)
            room_plan_link_guard(hass, entry, own)
        pairing_phase("first_message")  # the progress step: "Waiting for the first message from the Hub"
        result = await async_wait_room_plan_link(hass, entry, expected, private_expected=committed_private)
        room_plan_link_guard(hass, entry, own)
        if old_base and not needs_reload:  # a reload starts it with the entry; it never holds up or fails the link
            hass.async_create_background_task(async_retire_after_link(hass, entry, plan.observed_settings),
                                              "emthera old MQTT discovery entities")
        return {**result, "controller_id": plan.controller_id, "room_ids": list(plan.room_ids),
                "admin_logout_confirmed": client.logout_confirmed, "authorizes_physical_outputs": False}
    except BaseException as error:
        # Unlike the native route, this link authorizes nothing: once its
        # settings are saved (committed) the saved link keeps running, so the
        # session's values stay alive while the user reads the error (the E32
        # telemetry and the boiler values need no link). Before that, the
        # previous link runs again.
        if committed_private is None:
            _resume_link(hass, entry, paused)
        if isinstance(error, asyncio.CancelledError):
            raise
        if isinstance(error, ControllerProvisioningError):
            raise
        code = str(error) if isinstance(error, ControllerLinkError) else "controller_connection_failed"
        raise ControllerProvisioningError(code, device_may_have_changed=device_changed) from None


# WP2 (1.4.10, EISEN-EERSTE-HUIS 5.2): the progress text per phase of a pairing (options.progress.<action>).
PROGRESS_ACTIONS = {"connect": "controller_connect", "restart": "controller_restart",
                    "first_message": "controller_first_message"}
# 5.3: a failure after the Hub got its new settings says its reason, never only "settings may already be on the Hub".
# These reasons' own texts are right after a change; a change made meanwhile has one text; any other: the general one.
AFTER_CHANGE_SHOWN = frozenset(("controller_boot_unconfirmed", "controller_mqtt_unconfirmed",
                                "controller_connection_unconfirmed", "controller_connection_failed",
                                "controller_auth_failed"))
CHANGED_DURING_PAIRING = frozenset(("setup_changed", "controller_settings_changed", "controller_changed",
                                    "controller_connection_changed"))


def shown_error(code, device_may_have_changed, *, room_plan=False, login=False):
    """The error of a failed pairing. room_plan: the room plan route (its form may have the MQTT fields); login: Home
    Assistant sent an MQTT login with the link. form_error then fits it to the form it is shown on."""
    if room_plan and not login and code == "controller_broker_setup_required":
        return "controller_mqtt_login_needed"  # EISEN-EERSTE-HUIS 2.1: fill in the MQTT login here
    if login and code == "controller_broker_setup_required":
        return "controller_mqtt_refused_by_hub"  # the Hub refused the save that carried Home Assistant's login (400)
    if device_may_have_changed and code not in AFTER_CHANGE_SHOWN:
        if code in CHANGED_DURING_PAIRING:
            code = "controller_changed_during_pairing"
        elif code == "controller_unreachable":
            code = "controller_no_answer_after_change"  # no answer at all, never "an answer it did not expect" (R4)
        else:
            code = "controller_partial_connection"
    if room_plan and code == "controller_mqtt_unconfirmed":
        # The broker took the login, so the Hub probably does not reach the address it got; or the Hub uses a broker
        # or login of its own. Both point to the form's MQTT fields (form_error: the Hub's own page when it has none).
        return "controller_mqtt_unconfirmed_login" if login else "controller_mqtt_unconfirmed_fields"
    return code


# WP2 round 2 (R4): texts that point to the form's MQTT fields, and what the form says when it has none (a Hub Home
# Assistant heard, R1): the Hub's own page. controller_mqtt_unconfirmed itself is also the older-rooms route's text.
NEEDS_MQTT_FIELDS = {"controller_mqtt_unconfirmed_fields": "controller_mqtt_unconfirmed",
                     "controller_mqtt_unconfirmed_login": "controller_mqtt_unconfirmed",
                     "controller_mqtt_login_needed": "controller_broker_setup_required"}


# Round 3: the refusals after which Home Assistant leaves the Hub's MQTT as it is: it heard the Hub (R1), or the Hub said
# its own MQTT connection is up (S1).
MQTT_LEFT_ALONE = frozenset(("controller_mqtt_working", "controller_mqtt_connected"))


def form_error(code, mqtt_fields):
    """The error as the Hub connection form shows it: a text about its MQTT fields only when it has them."""
    return code if mqtt_fields else NEEDS_MQTT_FIELDS.get(code, code)


def _mqtt_login(user_input):
    """The hub_mqtt.HubBroker the form's MQTT fields ask for, or None when user name and password are both empty: the
    Hub keeps its own MQTT settings (EISEN-EERSTE-HUIS 2.3).

    WP2 round 2: the broker address is the form's own field (R2: shown and filled in by Home Assistant, open to change),
    and only an address the Hub can use goes further (R3)."""
    username, secret = user_input.get("mqtt_username", ""), user_input.get("mqtt_password", "")
    if type(username) is not str or type(secret) is not str:
        raise ControllerLinkError("mqtt_login_incomplete")
    username = username.strip()
    if not username and not secret:
        return None
    if not username or not secret:
        raise ControllerLinkError("mqtt_login_incomplete")
    typed = hub_mqtt.parse_broker(user_input.get("mqtt_broker", ""))
    if typed is None:
        raise ControllerLinkError("mqtt_broker_required")
    if not hub_mqtt.hub_can_use(typed[0]):
        raise ControllerLinkError("mqtt_broker_not_for_hub")
    return hub_mqtt.HubBroker(typed[0], typed[1], username, secret)


def _mqtt_typed(user_input):
    """True when the MQTT user name or password field holds something."""
    username, secret = user_input.get("mqtt_username"), user_input.get("mqtt_password")
    return (type(username) is str and bool(username.strip())) or (type(secret) is str and bool(secret))


async def _phase_or_end(task, changed):
    """Done when the pairing reaches its next phase or ends (closing the window cancels this, never the pairing)."""
    waiter = asyncio.ensure_future(changed.wait())
    try:
        await asyncio.wait({task, waiter}, return_when=asyncio.FIRST_COMPLETED)
    finally:
        waiter.cancel()


class ControllerSetupFlow:
    """One form and native progress lifecycle, no room wizard or raw profiles."""

    async def async_step_controller_connection(self, user_input=None):
        entry = self.config_entry
        errors = {}
        error = getattr(self, "_controller_error", None)
        if error is not None:
            self._controller_error = None
            # The way back from a refused attempt (progress done). When the attempt ended before its first network wait,
            # Home Assistant hands this form's own last input along: never a new submit (that one comes after the user
            # saw the refusal), else the same attempt starts again and again (HA-LINK-1, review (b)).
            user_input = None
        # WP2 (1.4.10, EISEN-EERSTE-HUIS point 2): the room plan route (no older Home Assistant rooms) asks for the MQTT
        # login too and puts it on the Hub. It needs Home Assistant's own MQTT: said before anything is filled in (2.4).
        mqtt = None if legacy_zones(entry) else await hub_mqtt.async_home_assistant_broker(self.hass)
        if mqtt is not None and mqtt.state != hub_mqtt.READY:
            return self.async_abort(reason="mqtt_missing" if mqtt.state == hub_mqtt.MISSING else "mqtt_not_running")
        # WP2 round 2 (R1): the MQTT fields only for a first pairing or a Hub without working MQTT; a Hub that is linked
        # and reports keeps its MQTT settings (its own page changes them). A Hub that said it has no broker gets them.
        # Round 3 (S1, S2): once Home Assistant left a Hub's MQTT alone in this dialog, none any more.
        mqtt_fields = mqtt is not None and not getattr(self, "_controller_mqtt_kept", False) and (
            getattr(self, "_controller_hub_without_broker", False) or not hub_reports(self.hass, entry))
        if error is not None:
            errors["base"] = form_error(error, mqtt_fields)
        if user_input is not None:
            # The MQTT fields come inside the folded section "More"; the flow reads them as one form.
            user_input = {**user_input, **user_input.get("more", {})}
            try:
                address = controller_address(user_input["address"])
                self._controller_form_address = address
                password = user_input.get("password", "")
                if type(password) is not str:
                    raise ControllerLinkError("controller_password_required")
                if not password:
                    # Never send a previously stored password to a changed host.
                    if address != entry.data.get(CONTROLLER_ADDRESS):
                        raise ControllerLinkError("controller_password_required")
                    password = entry.data.get(CONTROLLER_PASSWORD)
                if type(password) is not str or not 1 <= len(password) <= 128:
                    raise ControllerLinkError("controller_password_required")
                if mqtt_fields:
                    typed = user_input.get("mqtt_broker")
                    self._controller_form_broker = typed.strip() if type(typed) is str and typed.strip() else None
                    name = user_input.get("mqtt_username")
                    self._controller_form_username = name.strip() if type(name) is str and name.strip() else None
                    login = _mqtt_login(user_input)
                elif _mqtt_typed(user_input):
                    # The form had the fields, and meanwhile the Hub began to report (R1): nothing is sent; the next
                    # form has no MQTT fields and its submit pairs without them.
                    raise ControllerLinkError("controller_mqtt_working")
                else:
                    login = None
            except (KeyError, ControllerLinkError) as err:
                errors["base"] = str(err) if isinstance(err, ControllerLinkError) else "controller_address_invalid"
                if errors["base"] in MQTT_LEFT_ALONE:
                    self._controller_mqtt_kept, self._controller_hub_without_broker = True, False
            else:
                if login is not None:
                    # R2: checked at exactly the address and port the Hub gets, before anything is sent to the Hub (a
                    # wrong password changes nothing).
                    answer = await hub_mqtt.async_check_login(self.hass, login.host, login.port, login.username,
                                                              login.password)
                    if answer != hub_mqtt.LOGIN_OK:
                        errors["base"] = ("mqtt_login_refused" if answer == hub_mqtt.LOGIN_REFUSED
                                          else "mqtt_broker_unreachable")
            if not errors and user_input is not None:
                self._controller_broker = login  # this flow only, never stored
                if address.startswith("https://") and controller_pin.pin_for(address) is None:
                    # HUB-TLS P10: the first https connection to this address: show the key, the owner confirms it.
                    self._controller_pending = (address, password)
                    return await self.async_step_controller_pin()
                self._start_controller_task(entry, address, password)
                return await self.async_step_controller_connecting()
        fields = {
            vol.Required("address", default=getattr(self, "_controller_form_address",
                entry.data.get(CONTROLLER_ADDRESS, ""))): str,
            # No retained/suggested/default password is ever returned to a client.
            vol.Optional("password"): selector.TextSelector({"type": "password"}),
        }
        line = steps = ""
        from .options_navigation import async_flow_texts
        if errors.get("base") == "controller_source_conflict":
            steps = (await async_flow_texts(self.hass, "hub_link_text")).get("conflict_steps", "")
        if mqtt is not None:
            if mqtt_fields:
                more = {}
                # A typed user name stays after a refusal; a password is never put back.
                name = getattr(self, "_controller_form_username", None)
                more[vol.Optional("mqtt_username", description={"suggested_value": name} if name else None)] = str
                more[vol.Optional("mqtt_password")] = selector.TextSelector({"type": "password"})
                # R2: the broker address the Hub gets, shown and filled in (2.2: the user need not know it), open to
                # change; R3: only one the Hub can use, else empty to fill in. A typed one stays after a refusal.
                shown = getattr(self, "_controller_form_broker", None) or mqtt.hub_text
                more[vol.Optional("mqtt_broker", description={"suggested_value": shown} if shown else None)] = str
                # Open when the user needs a field in it: a first pairing (no login known of yet), the Hub said it has
                # none, an error names one, or one is typed. A Hub linked before got its login then: folded.
                closed = not (entry.data.get(CONTROLLER_ID) is None or name
                              or getattr(self, "_controller_hub_without_broker", False) or "mqtt" in errors.get("base", ""))
                fields[vol.Optional("more")] = section(vol.Schema(more), {"collapsed": closed})
            texts = await async_flow_texts(self.hass, "hub_link_text")
            line = texts.get("mqtt_line" if mqtt_fields else "mqtt_hub_line", "")
        return self.async_show_form(step_id="controller_connection", data_schema=vol.Schema(fields),
            errors=errors, description_placeholders={
                "mqtt": line, "steps": steps, "broker": getattr(self, "_controller_error_broker", None) or ""})

    def _start_controller_task(self, entry, address, password, *, confirmed_hub=None):
        self._controller_attempt = (address, password)  # kept in this flow only, for the question about another Hub
        self._controller_error_broker = None
        options = {"confirmed_hub": confirmed_hub} if confirmed_hub is not None else {}
        if getattr(self, "_controller_broker", None) is not None:
            options["broker"] = self._controller_broker  # WP2: the MQTT login goes on the Hub with the link
        work = async_connect_installation(self.hass, entry, address, password, **options)
        # WP2 (1.4.10, EISEN-EERSTE-HUIS 5.2): the progress step says which phase the pairing is in.
        self._controller_phase, self._controller_phase_changed = "connect", asyncio.Event()

        def phase(name):
            self._controller_phase = name
            self._controller_phase_changed.set()
        with pairing_attempt(phase):  # the task takes the pairing along (it copies the context it is made in)
            self._controller_task = self.hass.async_create_task(work, "Emthera connect controller")

    def _forget_unsaved_pin(self):
        """A key confirmed in this flow stays known only when the connection stored it with the entry."""
        pending = getattr(self, "_controller_pending", None)
        if pending and pending[0].startswith("https://"):
            pin = controller_pin.pin_for(pending[0])
            if pin is not None and self.config_entry.data.get(controller_pin.PIN_KEY) != controller_pin.pin_text(pin):
                controller_pin.forget_pin(pending[0])
        self._controller_pending = None

    async def async_step_controller_pin(self, user_input=None):
        """Trust on first use (HUB-TLS P10): show the key the Hub presents; the owner confirms it before anything is sent.

        Home Assistant makes the handshake itself and sends nothing; what the Hub advertises over http is not used.
        The fingerprint should be compared with the one on the Hub's own page. A key already confirmed for this
        address is never replaced here (that is the Repairs "confirm the Hub's new identity").
        """
        address, password = self._controller_pending
        entry = self.config_entry
        try:
            identity = await controller_pin.async_probe(address)
        except ControllerLinkError as err:
            self._controller_error = str(err)
            return await self.async_step_controller_connection()
        schema = vol.Schema({vol.Required("confirm", default=False): bool})
        placeholders = {"address": address, "fingerprint": identity.fingerprint,
                        "names": ", ".join(identity.names) or "-",
                        "valid_until": identity.not_after.strftime("%Y-%m-%d")}
        if user_input is None:
            return self.async_show_form(step_id="controller_pin", data_schema=schema,
                                        description_placeholders=placeholders)
        if user_input.get("confirm") is not True:
            return self.async_show_form(step_id="controller_pin", data_schema=schema,
                                        errors={"confirm": "confirm_required"}, description_placeholders=placeholders)
        controller_pin.register_pin(address, identity.spki)  # the entry stores it with the connection
        self._start_controller_task(entry, address, password)
        return await self.async_step_controller_connecting()

    async def async_step_controller_connecting(self, user_input=None):
        task = self._controller_task
        if not task.done():
            # Home Assistant shows this step again when the pairing reaches its next phase or ends.
            changed = getattr(self, "_controller_phase_changed", None) or asyncio.Event()
            changed.clear()
            watch = self.hass.async_create_task(_phase_or_end(task, changed), "Emthera connect phase")
            return self.async_show_progress(step_id="controller_connecting",
                progress_action=PROGRESS_ACTIONS[getattr(self, "_controller_phase", "connect")], progress_task=watch)
        try:
            self._controller_result = task.result()
        except asyncio.CancelledError:
            self._forget_unsaved_pin()
            self._controller_broker = None
            return self.async_abort(reason="controller_connection_cancelled")
        except AnotherHub as err:
            # HA-LINK-1: nothing was sent or saved; a key confirmed for this address stays known for the next step.
            address, password = self._controller_attempt
            if err.road == NOT_LINKED and not self._newest_backup():
                self._forget_unsaved_pin()
                self._controller_broker = None
                self._controller_error = "controller_new_hub_no_backup"
                return self.async_show_progress_done(next_step_id="controller_connection")
            self._controller_move = (address, password, err.identity)
            return self.async_show_progress_done(
                next_step_id="controller_other_hub" if err.road == SAME_SETTINGS else "controller_new_hub")
        except ControllerProvisioningError as err:
            self._forget_unsaved_pin()
            self._controller_error = self._failed(str(err), err.device_may_have_changed)
            return self.async_show_progress_done(next_step_id="controller_connection")
        except ControllerLinkError as err:
            self._forget_unsaved_pin()
            self._controller_error = self._failed(str(err), False)
            return self.async_show_progress_done(next_step_id="controller_connection")
        except Exception:
            self._forget_unsaved_pin()
            self._controller_error = self._failed("controller_connection_failed", False)
            return self.async_show_progress_done(next_step_id="controller_connection")
        self._controller_broker = None
        return self.async_show_progress_done(next_step_id="controller_connected")

    def _failed(self, code, device_may_have_changed):
        """The error the form shows; the MQTT login of the attempt is forgotten (the form asks for it again)."""
        from homeassistant.config_entries import UnknownEntry
        broker, self._controller_broker = getattr(self, "_controller_broker", None), None
        try:
            room_plan = not legacy_zones(self.config_entry)
        except UnknownEntry:  # the installation was removed meanwhile
            room_plan = False
        if room_plan and broker is None and code == "controller_broker_setup_required":
            self._controller_hub_without_broker = True  # R1: the Hub has no MQTT login: the form offers the fields
        if code in MQTT_LEFT_ALONE:
            # Round 3 (S1, S2): Home Assistant left this Hub's MQTT alone; the rest of the dialog offers no MQTT fields,
            # also when the Hub had no broker earlier in it.
            self._controller_mqtt_kept, self._controller_hub_without_broker = True, False
        shown = shown_error(code, device_may_have_changed, room_plan=room_plan, login=broker is not None)
        # S4: the address as the form's field spells it (":port" only when it is not 1883).
        self._controller_error_broker = (hub_mqtt.broker_text(broker.host, broker.port)
                                         if shown == "controller_mqtt_unconfirmed_login" else None)
        return shown

    def _newest_backup(self):
        """The newest backup Home Assistant keeps of this installation (the restore form's own first choice), or None."""
        from .e32_backup import backups
        manager = backups(self.hass, self.config_entry)
        records = manager.records() if manager is not None else []
        return records[0] if records else None

    def _old_device_tick(self, step_id, user_input, placeholders):
        """The one tick of L1 and L2: the old device is switched off. True when it is set."""
        if user_input is not None and "old_device_off" not in user_input:
            user_input = None  # the address form's input handed on past a progress that ended at once: not an answer
        if user_input is not None and user_input.get("old_device_off") is True:
            return True
        errors = {"base": "controller_old_device_off_required"} if user_input is not None else {}
        return self.async_show_form(step_id=step_id, errors=errors, description_placeholders=placeholders,
                                    data_schema=vol.Schema({vol.Required("old_device_off", default=False):
                                                            selector.BooleanSelector()}))

    async def async_step_controller_other_hub(self, user_input=None):
        """L1: another Hub that already holds this installation's settings. On yes the normal link, for that Hub only."""
        move = getattr(self, "_controller_move", None)
        if move is None:
            return await self.async_step_controller_connection()
        address, password, identity = move
        answer = self._old_device_tick("controller_other_hub", user_input, {"address": shown_address(address)})
        if answer is not True:
            return answer
        self._controller_move = None
        self._start_controller_task(self.config_entry, address, password, confirmed_hub=identity)
        return await self.async_step_controller_connecting()

    async def async_step_controller_new_hub(self, user_input=None):
        """L2: another Hub, not linked to an Emthera installation. On yes the restore steps, with this Hub's address,
        its password (kept in this flow, never shown) and the newest backup chosen; nothing is sent before that."""
        from homeassistant.util import dt as dt_util
        move = getattr(self, "_controller_move", None)
        newest = self._newest_backup()
        if move is None or newest is None:
            return await self.async_step_controller_connection()
        address, password, _identity = move
        created = await async_date_words(self.hass, dt_util.parse_datetime(newest["created"]))
        answer = self._old_device_tick("controller_new_hub", user_input,
                                       {"address": shown_address(address), "created": created})
        if answer is not True:
            return answer
        self._controller_move = self._controller_broker = None  # the restore puts the backup's MQTT settings back
        self._restore_choice = (newest["id"], address)
        self._restore_carried = (address, password)
        return await self.async_step_e32_restore()

    async def async_step_controller_connected(self, user_input=None):
        if user_input is not None:
            return self.async_abort(reason="controller_connection_complete")
        rooms = len(self._controller_result["room_ids"])
        from .options_navigation import async_flow_texts
        texts = await async_flow_texts(self.hass, "hub_link_text")
        words = texts["rooms_one"] if rooms == 1 else texts["rooms_many"].replace("{n}", str(rooms))
        if rooms == 0 and hasattr(self, "async_step_e32_room_add"):
            # A new installation: the next step is its first room (the same dialog goes on).
            return self.async_show_form(step_id="controller_connected_first_room", data_schema=vol.Schema({}))
        return self.async_show_form(step_id="controller_connected", data_schema=vol.Schema({}),
            description_placeholders={"rooms": words})

    async def async_step_controller_connected_first_room(self, user_input=None):
        """E32 connected without rooms: submit opens the room form (e32_room_flow.py)."""
        from homeassistant.exceptions import HomeAssistantError
        link = self._e32_link()
        if link is None:
            return self.async_abort(reason="controller_connection_complete")
        try:
            self._e32_plan = await link.async_read()
        except HomeAssistantError as err:
            return self._e32_abort_failure(err)
        return await self.async_step_e32_room_add()

    @callback
    def async_remove(self):
        task = getattr(self, "_controller_task", None)
        if task is not None and not task.done() and not task.cancelling():
            task.cancel()
        self._controller_task = None
        # A window closed at the question about another Hub (or anywhere): a key confirmed here and not saved is forgotten.
        try:
            self._forget_unsaved_pin()
        except Exception:  # noqa: BLE001 - the entry may be gone; closing the window never fails
            self._controller_pending = None
        self._controller_move = self._restore_carried = self._controller_broker = None
        super().async_remove()
