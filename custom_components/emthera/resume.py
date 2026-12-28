""""Control again" (WEER-REGELEN-1414): the owner's own action after the Hub stopped itself, or behind the address lock.

The Hub tells it only over its web interface (``GET /config/heating/resume``, docs/RESTAPI.md; not on MQTT), so it is read
while there is something to say: a stop (``active.demoted``) or a warning of the address. A listener of the hub's own
telemetry, no timer: read when the situation changes and at most every READ_SECONDS while it lasts. A Hub without the route
(404) is asked once per restart or reconnect: no button and the words stay as they were.

The button exists only where pressing helps (offered), and pressing sends ``{"action": "resume"}``.
"""
from __future__ import annotations

import logging
import math

from homeassistant.components.button import ButtonEntity
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .controller_link import HEATING_RESUME, ControllerLinkError, ControllerLoginRejected, HeatingPlanRejected
from .failure_log import coded_error
from .heating_link import HubEntity
from .hub_controls import STOPS, hub_stopped

_LOGGER = logging.getLogger(__name__)

READ_SECONDS = 30
STOP_WAITS = ("button", "quiet", "zero", "no_confirm", "no_turns", "address")
LOCK_WAITS = ("quiet", "turn", "button", "no_turns")
# The words of a refused press (409), by the Hub's word. Those with no sentence here have nothing to say.
REFUSALS = {"boiler_kept_burning": "resume_kept_burning", "given_back": "resume_given_back",
            "address_wait": "resume_address_wait", "address_no_turns": "resume_address_no_turns",
            **{word: "resume_takeover_first" for word in (
                "takeover_first", "restart_required", "active_mode_not_released", "step_missing", "wizard_not_saved")}}
NOTHING_TO_DO = ("not_stopped", "not_ems")


def _count(value):
    return value is None or type(value) is int and value >= 0


def parse(value):
    """The Hub's answer as it is, or None when it is not the document of docs/RESTAPI.md."""
    if type(value) is not dict:
        return None
    lock = value.get("lock")
    refused = value.get("refused")
    if (type(value.get("available")) is not bool or type(value.get("asked")) is not bool
            or not (refused is None or type(refused) is str)
            or value.get("stop") not in (None, *STOPS) or value.get("stop_waits") not in (None, *STOP_WAITS)
            or not _count(value.get("stop_wait_s"))):
        return None
    if lock is not None and (type(lock) is not dict or lock.get("waits") not in LOCK_WAITS
                             or not _count(lock.get("wait_s"))):
        return None
    return value


def current(hub):
    """The last answer, while the Hub is heard."""
    return getattr(hub, "resume_doc", None) if hub.fresh else None


def _address_warning(status):
    active = status.get("active") if type(status) is dict else None
    warnings = active.get("warnings") if type(active) is dict else None
    return tuple(sorted(str(word) for word in warnings if str(word).startswith("address_"))) if type(warnings) is list else ()


def offered(hub):
    """Whether pressing helps now: the Hub accepts it and the stop or the lock waits for the press."""
    doc = current(hub)
    if doc is None or not doc["available"] or doc["refused"] is not None:
        return False
    lock = doc["lock"]
    if lock is not None and lock["waits"] == "button" and _address_warning(hub.status):
        return True
    return doc["stop_waits"] == "button" and not doc["asked"] and doc["stop"] == hub_stopped(hub.status)


def _minutes(word, seconds):
    """{"resume": the sentence with a number, "minutes": rounded up}; None without a time."""
    if not seconds:
        return None
    minutes = math.ceil(seconds / 60)
    return {"resume": word + ("_one" if minutes == 1 else ""), "minutes": minutes}


def stop_step(hub):
    """What you do about the stop, as values of the message (heating_problem.render); None: the words without this route.
    The choices are those of the Hub's page (data/html/ems-address.js, stopDo)."""
    doc, why = current(hub), hub_stopped(hub.status)
    if doc is None or why is None or doc["stop"] != why:
        return None
    if doc["refused"] in ("takeover_first", "boiler_kept_burning"):
        return None
    if doc["refused"] == "given_back":  # after another thermostat it may still be connected
        return {"resume": "back" if why == STOPS[0] else "left"}
    waits, asked = doc["stop_waits"], "_asked" if doc["asked"] else ""
    if waits == "button":
        # The Hub never waits for the press once it has it (PlusBoilerControl::stopWaits), so no sentence for that.
        if doc["asked"] or not doc["available"] or doc["refused"] is not None:
            return None
        confirmed = type((hub.status.get("active") or {}).get("confirmation")) is dict
        # After the read-back stop another thermostat may have taken the confirmation (P10): that one first.
        return {"resume": "disconnect" if why == STOPS[0] or not confirmed else "again"}
    if waits == "quiet":
        return _minutes("quiet" + asked, doc["stop_wait_s"])
    if waits in ("zero", "address"):
        return {"resume": waits + asked}
    return {"resume": waits} if waits in ("no_confirm", "no_turns") else None


def lock_step(hub):
    """What you do about the address lock, as values of its message; None: the words without this route."""
    doc = current(hub)
    lock = doc["lock"] if doc is not None else None
    if lock is None:
        return None
    # A stop nobody pressed for stays after the lock: then "you need not do anything" would not be true.
    then = doc["stop"] is not None and not doc["asked"]
    if lock["waits"] == "quiet":
        word = ("quiet_then" if then else "quiet") if lock.get("automatic_left") else "quiet_press"
        return _minutes(word, lock.get("wait_s"))
    return {"resume": "turn_then" if then and lock["waits"] == "turn" else lock["waits"]}


async def async_resume(hass, hub):
    """The press. The Hub's answer replaces the last one; a refusal raises HomeAssistantError with its own sentence."""
    link = getattr(hub, "plan", None)
    if link is None:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="resume_unavailable")
    try:
        answer = await link.async_call(lambda client: client.async_resume(), write=True)
    except HeatingPlanRejected as err:
        if err.error in NOTHING_TO_DO:
            return
        raise coded_error(HomeAssistantError, REFUSALS.get(err.error, "resume_refused"), err.error) from None
    except ControllerLinkError as err:
        from .room_plan import plan_error  # a refused or factory password, a full Hub, too many attempts: their own sentence
        # A 401 or 403 on the press itself: the password's sentence, not "could not be reached to change the room plan".
        if str(err) == "controller_auth_failed":
            err = ControllerLoginRejected()
        raise plan_error(err) from None
    doc = parse(answer)
    if doc is not None and doc["lock"] is not None and doc["lock"]["waits"] == "button":
        # The lock opens at the boiler's next turn and answers "button" until then: say that the press is taken.
        doc = {**doc, "lock": {**doc["lock"], "waits": "tried"}}
    hub.resume_doc = doc
    hub.notify()


class ResumeButton(HubEntity, ButtonEntity):
    """"Control again": exists only while pressing helps (offered)."""

    _attr_translation_key = "resume"
    _attr_icon = "mdi:play-circle-outline"

    def __init__(self, entry, hub):
        self._attach(hub, "hub_resume")
        self._entry = entry

    @property
    def available(self):
        return offered(self.hub)

    async def async_press(self):
        await async_resume(self.hass, self.hub)


class ResumeReader:
    """Reads the Hub's answer while there is a stop or a lock and takes the button away when pressing no longer helps."""

    def __init__(self, hass, entry, hub):
        self.hass, self.entry, self.hub = hass, entry, hub
        self._task = None
        self._running = False
        self._situation = None
        self._read_at = None
        self._no_route = False
        self._seen = self._restarts()

    def _restarts(self):
        return getattr(self.hub, "boots", 0), getattr(self.hub, "reconnects", 0)

    @callback
    def start(self):
        remove = self.hub.add_listener(self.changed, first=True)  # before the messages and entities that read the answer
        self.changed()

        @callback
        def stop():
            remove()
            if self._task is not None and not self._task.done():
                self._task.cancel()
        return stop

    @callback
    def changed(self):
        hub = self.hub
        if not hub.fresh:
            return
        if self._seen != self._restarts():
            self._seen, self._no_route, self._situation = self._restarts(), False, None
            hub.resume_doc = None  # perhaps other software
            self._tidy()  # no button of before the restart, also not while the new answer is not there yet
        situation = (hub_stopped(hub.status), _address_warning(hub.status))
        if not any(situation):
            hub.resume_doc, self._situation = None, None
            self._tidy()
            return
        if self._no_route:
            self._tidy()
            return
        now = hub.clock()
        if not self._running and (situation != self._situation or now - self._read_at >= READ_SECONDS):
            self._situation, self._read_at, self._running = situation, now, True
            self._task = self.hass.async_create_background_task(self._read(), f"{DOMAIN}_resume_read")
        if getattr(hub, "resume_doc", None) is not None:
            self._tidy()

    async def _read(self):
        try:
            doc = parse(await self.hub.plan.async_call(lambda client: client.async_read(HEATING_RESUME)))
        except ControllerLinkError as err:
            if str(err) != "controller_update_required":
                _LOGGER.debug("Reading Control again from the Hub failed: %s", err)
                return
            self._no_route, doc = True, None
        finally:
            self._running = False
        if doc != getattr(self.hub, "resume_doc", None):
            self.hub.resume_doc = doc
            self.hub.notify()

    @callback
    def _tidy(self):
        """No button left behind, not as "Unavailable" either."""
        if offered(self.hub):
            return
        registry = er.async_get(self.hass)
        entity_id = registry.async_get_entity_id("button", DOMAIN, f"{self.hub.prefix}_hub_resume")
        record = registry.async_get(entity_id) if entity_id is not None else None
        if record is not None and record.config_entry_id == self.entry.entry_id:
            registry.async_remove(entity_id)


def start_resume(hass, entry, hub):
    return ResumeReader(hass, entry, hub).start()


async def async_setup_buttons(hass, entry, async_add_entities):
    """Product entries: the button, only while pressing helps."""
    from .heating_link import add_options, heating_hub, track_entities
    from .product import is_product
    if not is_product(entry):
        return
    hub = heating_hub(hass, entry)

    def wanted(hub):
        if offered(hub):
            yield ("resume",), lambda: ResumeButton(entry, hub)
    entry.async_on_unload(track_entities(hub, async_add_entities, add_options(hass, entry), wanted))
