"""One explicit user operation joins the existing native MQTT owner and Store.

No second worker, MQTT publisher, readiness override or persistent approval is
introduced. The current saved installation must remain exact throughout.
"""
from __future__ import annotations

import asyncio
import contextlib
import contextvars

from .const import DOMAIN
from .controller_link import ControllerLinkError
from .product import configuration_snapshot

CONNECTION_TIMEOUT = 90
# WP2 (1.4.10, EISEN-EERSTE-HUIS 5.1): after the restart the link asked for, the Hub's first report may take minutes:
# its broker attempts back off (5, 10, 20, 40, then 60 s; firmware BrokerRetry). 90 s stopped first pairings halfway.
FIRST_REPORT_TIMEOUT = 300


class PairingAttempt:
    """One pairing the user started: what its progress step shows, and whether the Hub restarted in it."""

    __slots__ = ("listener", "restarted")

    def __init__(self, listener=None):
        self.listener, self.restarted = listener, False


_ATTEMPT = contextvars.ContextVar("emthera_pairing_attempt", default=None)


@contextlib.contextmanager
def pairing_attempt(listener=None):
    """Work started inside (a task created here) belongs to one pairing; listener(phase) hears its phases."""
    token = _ATTEMPT.set(PairingAttempt(listener))
    try:
        yield
    finally:
        _ATTEMPT.reset(token)


def current_attempt():
    return _ATTEMPT.get()


def pairing_phase(phase):
    """The pairing reached its next phase: "restart" (the Hub restarts) or "first_message" (waiting for its first
    report). Outside a pairing nothing happens."""
    attempt = _ATTEMPT.get()
    if attempt is None:
        return
    if phase == "restart":
        attempt.restarted = True
    if attempt.listener is not None:
        attempt.listener(phase)




def _guard(hass, entry, source, expected, private_expected=None):
    from . import _selected_native_plan_source
    from .native_plan import native_entry_state
    if (hass.config_entries.async_get_entry(entry.entry_id) is not entry
            or configuration_snapshot(entry) != expected
            or _selected_native_plan_source(entry) != source
            or private_expected is not None and native_entry_state(entry) != private_expected):
        raise ControllerLinkError("setup_changed")
    if source is None:  # the E32 room plan link has no native room profile
        return
    try:
        source.validate_native(hass, entry)
    except ValueError:
        raise ControllerLinkError("setup_changed") from None


def _connection(hass, entry, source):
    from .v1_mqtt import NativeShadowConnection
    from .v1_wire import ShadowClient
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
    runtime, connection = state.get("v1_runtime"), state.get("v1_connection")
    if (runtime is None or not runtime.enabled or runtime.native_plan_source != source
            or not isinstance(connection, NativeShadowConnection) or connection.runtime is not runtime
            or connection.entry is not entry or connection.closed or connection.graph_profile is not None
            or connection.worker is None or connection.worker.done()
            or not isinstance(connection.client, ShadowClient)
            or connection.client.native_plan_source != source):
        return None
    return connection


async def async_wait_controller_connection(hass, entry, source, expected, *, private_expected=None,
                                           previous_connection=None, guard=None):
    """Wait for the existing entry-update listener's reload, never start another.

    guard: called instead of the exact entry check (the room plan link guards only what it saved)."""
    from homeassistant.config_entries import ConfigEntryState
    changed = asyncio.Event()
    remove = entry.async_on_state_change(changed.set)
    try:
        async with asyncio.timeout(CONNECTION_TIMEOUT):
            while True:
                changed.clear()
                if guard is not None:
                    guard()
                else:
                    _guard(hass, entry, source, expected, private_expected)
                connection = _connection(hass, entry, source)
                if connection is not None and connection is not previous_connection:
                    return connection
                if entry.state in (ConfigEntryState.SETUP_ERROR, ConfigEntryState.SETUP_RETRY,
                                    ConfigEntryState.MIGRATION_ERROR):
                    raise ControllerLinkError("controller_connection_failed")
                await changed.wait()
    except TimeoutError:
        raise ControllerLinkError("controller_connection_unconfirmed") from None
    finally:
        remove()


async def async_refresh_controller_readback(hass, entry, source, expected, connection, *, private_expected=None):
    """An explicit save may renew DATA proof, never its source or authority."""
    changed = asyncio.Event()
    unsubscribe = connection.runtime.add_listener(changed.set)
    remove_state = entry.async_on_state_change(changed.set)
    client = connection.client

    def guard():
        _guard(hass, entry, source, expected, private_expected)
        if _connection(hass, entry, source) is not connection or connection.client is not client:
            raise ControllerLinkError('controller_connection_changed')
        if client.journal['staged'] is not None:
            raise ControllerLinkError('controller_plan_pending')

    try:
        async with asyncio.timeout(CONNECTION_TIMEOUT):
            guard()
            if not client.native_plan_readback_ready:
                await connection.async_graph_command('readback')
            while True:
                changed.clear()
                guard()
                if client.native_plan_readback_ready:
                    return
                await changed.wait()
    except TimeoutError:
        raise ControllerLinkError('controller_readback_unconfirmed') from None
    finally:
        unsubscribe()
        remove_state()


async def async_synchronise_controller_plan(hass, entry, source, expected, *, private_expected=None,
                                            previous_connection=None):
    """Prepare/apply this user's exact saved intent, using the SAME native worker.

    Called only by an authenticated explicit configure/apply action. Approval is
    the worker's volatile current-session review tuple, never an entry flag or
    a restored journal. ACK alone is not completion: actual verified readback
    and a validated current room state are required.
    """
    _guard(hass, entry, source, expected, private_expected)
    connection = await async_wait_controller_connection(hass, entry, source, expected,
        private_expected=private_expected, previous_connection=previous_connection)
    _guard(hass, entry, source, expected, private_expected)
    client, runtime = connection.client, connection.runtime
    changed = asyncio.Event()
    unsubscribe = runtime.add_listener(changed.set)
    remove_state = entry.async_on_state_change(changed.set)

    def guard():
        _guard(hass, entry, source, expected, private_expected)
        if _connection(hass, entry, source) is not connection or connection.client is not client:
            raise ControllerLinkError("controller_connection_changed")

    async def wait(predicate):
        while True:
            changed.clear()
            guard()
            if predicate():
                return
            await changed.wait()

    try:
        async with asyncio.timeout(CONNECTION_TIMEOUT):
            await wait(lambda: client.native_plan_readback_ready)
            guard()
            # A pending ambiguous operation must first be resolved by the
            # existing fresh readback path, never overwritten by this action.
            if client.journal["staged"] is not None:
                raise ControllerLinkError("controller_plan_pending")
            await connection.async_graph_command("prepare")
            guard()
            if client.journal["staged"] is not None:
                # Compiler and final Store awaits already fenced the exact
                # native desired plan. No raw incoming profile/data is adopted.
                reviewed = client.review_candidate()
                await connection.async_graph_command("apply", reviewed)
                guard()
            await wait(lambda: client.current_native_room_state_verified
                       and set(runtime.decisions) == set(runtime.rooms))
            guard()
            accepted = client.journal["accepted"]
            if (accepted is None or client.journal["staged"] is not None
                    or not client.native_desired_matches(accepted["config"])):
                raise ControllerLinkError("controller_plan_unconfirmed")
            return {"controller_id": source.policy.controller_id,
                    "profile_digest": source.policy.profile_digest,
                    "config_digest": accepted["config_digest"],
                    "revision": accepted["config"]["revision"],
                    "room_ids": sorted(runtime.rooms),
                    "mqtt_session_verified": True, "room_plan_applied": True,
                    "qualified_temperature_rooms": sorted(
                        key for key, value in runtime.observations.items() if value.quality == "qualified"),
                    "authorizes_physical_outputs": False}
    except TimeoutError:
        raise ControllerLinkError("controller_plan_unconfirmed") from None
    finally:
        unsubscribe()
        remove_state()


TELEMETRY_POLL = 1


async def async_wait_room_plan_link(hass, entry, expected, *, private_expected=None):
    """Wait for the reloaded entry's own link and the E32's first heating report.

    The E32 room plan link has no room plan to confirm over MQTT. Its proof is
    that the reloaded entry runs its one connection and that the E32's heating
    state arrives at this installation's MQTT prefix (the retained
    fw/state/heating and fw/config/plan, with the E32 online: its heartbeat
    comes every 60 s): the E32 is on the same broker as Home Assistant.

    The entry is exactly this link's when the wait starts; from then on only what the link saved is guarded
    (controller_setup_flow.room_plan_link_state). After a restart in a pairing the user started (the Hub
    connection form) the first report gets FIRST_REPORT_TIMEOUT.
    """
    from .controller_setup_flow import room_plan_link_guard, room_plan_link_state
    _guard(hass, entry, None, expected, private_expected)
    own = room_plan_link_state(entry)

    def guard():
        room_plan_link_guard(hass, entry, own)
    connection = await async_wait_controller_connection(hass, entry, None, expected,
                                                        private_expected=private_expected, guard=guard)
    attempt = current_attempt()
    window = FIRST_REPORT_TIMEOUT if attempt is not None and attempt.restarted else CONNECTION_TIMEOUT
    try:
        async with asyncio.timeout(window):
            while True:
                guard()
                current = _connection(hass, entry, None)
                if current is not connection:
                    # A reload this link's own saves queued (the link switched off,
                    # the old rooms removed, switched on) replaced the connection:
                    # follow the new one instead of reporting a failure. What the
                    # link saved is still exactly as it saved it (guard).
                    connection = current if current is not None else await async_wait_controller_connection(
                        hass, entry, None, expected, private_expected=private_expected,
                        previous_connection=connection, guard=guard)
                    continue
                hub = hass.data.get(DOMAIN, {}).get(entry.entry_id, {}).get("heating_hub")
                if hub is not None and hub.fresh:
                    return {"mqtt_session_verified": True, "room_plan_applied": False,
                            "heating_report_received": True}
                await asyncio.sleep(TELEMETRY_POLL)
    except TimeoutError:
        raise ControllerLinkError("controller_mqtt_unconfirmed") from None
