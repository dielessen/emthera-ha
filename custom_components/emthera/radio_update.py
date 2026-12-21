"""The Hub's radio chip as its own software update (S-HA-2 package C; A13 W13, 1.4.13).

The Hub (the new board) has a second chip, an ESP32-C6, with software of its own. Since 1.4.13 that software travels inside the
Hub's own software and the Hub puts it in its radio compartment itself. This module gives the chip a second update entity next
to the Hub's own Firmware entity, which it never touches (its own unique id ``<prefix>_radio_firmware`` and translation key
``radio_firmware``).

The Hub decides, Home Assistant calculates nothing: ``GET /status/radio`` carries the object ``software`` (A13-KOPPELVLAK-1413):

- installed version = ``software.chip_version`` (what the chip runs);
- latest version = ``software.stored_version`` (what waits in the radio compartment), shown as an update only when the Hub says
  ``software.can_install``;
- Install is possible only then, and asks the Hub ``POST /radio/update``; then the entity follows ``software.state`` and
  ``software.progress`` until the chip reports the stored version, or the Hub says it failed.

Home Assistant asks the update website nothing and sends the Hub no file for the chip any more. A Hub on 1.4.12 has no ``software``
object: its entity then keeps its version, shows no update and no button, and says nothing (no error, never Unavailable).

The entity exists only when the Hub reports a radio chip that takes software: ``GET /status/radio`` answers (the old gateway has
no such route), the chip is fitted and its own version is known. Without one nothing is created, so nothing is ever
Unavailable or Unknown for a device that has no radio chip. Once it exists it keeps its last known version when the Hub is
briefly unreachable, as the Hub's own entity does.
"""
from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
import re
import time

import aiohttp
from homeassistant.components.update import UpdateDeviceClass, UpdateEntity, UpdateEntityFeature
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval

from .entity_guard import is_added
from . import firmware_update as main
from .const import CONF_TOPIC_PREFIX, DOMAIN
from .failure_log import log_failure
from .controller_link import (ControllerLinkError, ControllerLoginRejected, RadioActionRejected, SESSION_WAITS,
                              async_login_waiting)
from .controller_setup_flow import CONTROLLER_ADDRESS, CONTROLLER_PASSWORD

_LOGGER = logging.getLogger(__name__)
CHECK_INTERVAL = timedelta(hours=6)
ACTIVE_INTERVAL = timedelta(seconds=60)   # the tick of the short rhythm; it reads only when something is going on (never when idle)
OFFER_EVERY_S = 600    # an offer that only waits (``can_install``, nothing busy): looked at every ten minutes
GRACE_POLLS = 12       # a "failed" state or a chip that does not run counts after an install only once the Hub was seen busy, or after this many reads
_monotonic = time.monotonic
INSTALL_WAIT_S = 600   # route R (the Hub's flasher) and route U (the chip itself) both end well inside ten minutes
POLL_S = 5
# The Hub's own version as its tag or plain text gives it: "v1.4.6-hub", "1.2.0", "v1.2.0+build" (the firmware's own rule).
HUB_VERSION = re.compile(r"v?(\d{1,5})\.(\d{1,5})\.(\d{1,5})(?:[-+].*)?")
BUILD_ID = re.compile(r"0x[0-9A-F]{8}")
CHIP_VERSION = re.compile(r"\d{1,5}\.\d{1,5}\.\d{1,5}")
# The keys of software.state (A13-KOPPELVLAK-1413 hoofdstuk 2); a key this version does not know is read as "no statement".
STATES = ("not_fitted", "installing", "preparing", "prepare_failed", "prepare_blocked", "starting", "chip_not_running", "failed",
          "chip_version_unknown", "not_now", "unavailable", "available", "done", "current")
# The refusals of POST /radio/update (hoofdstuk 5) -> the translated error (exceptions.<key>); every other code is "refused".
REFUSALS = {"route_running": "radio_busy", "staging": "radio_staging", "gate_closed": "radio_not_now",
            "not_newer": "radio_not_newer", "nothing_to_install": "radio_up_to_date",
            "chip_version_unknown": "radio_chip_version_unknown"}
INSTALL_ERRORS = ("radio_busy", "radio_staging", "radio_not_now", "radio_not_newer", "radio_up_to_date", "radio_chip_version_unknown",
                  "radio_refused", "radio_install_failed", "radio_chip_not_running", "radio_not_confirmed", "radio_hub_update_first", "radio_release_unknown")
# What a person reads under the entity (release_summary) per ``software.state``, English and Dutch: the Hub's own sentences
# (A13-BLOK-LIJST-VOORAF-1413, chapter 3; the page "Software update" of the Hub), word for word. Where the Hub has a button or a
# link of its own ("Probeer opnieuw", "Radiochip herstellen"), the sentence says in plain words that it is done on the Hub.
TEXTS = {
    "starting": ("The radio chip is starting.", "De radiochip start op."),
    "preparing": ("The Hub is getting the new radio software ready.", "De Hub zet de nieuwe radiosoftware klaar."),
    "prepare_failed": ("The Hub could not get the new radio software ready. Try again on the Hub.",
                       "De Hub kon de nieuwe radiosoftware niet klaarzetten. Probeer het opnieuw op de Hub."),
    "prepare_blocked": ("The Hub did not get this update's radio software ready, because newer radio software was stored before.",
                        "De Hub heeft de radiosoftware van deze update niet klaargezet, omdat er eerder nieuwere radiosoftware stond."),
    "chip_not_running": ("The radio chip is not running. The Hub tries to repair it; if that does not work, repair it yourself on the Hub.",
                         "De radiochip draait niet. De Hub probeert hem te herstellen; lukt dat niet, herstel hem dan zelf op de Hub."),
    "chip_version_unknown": ("The Hub cannot read the version of the radio chip, so it offers no update.",
                             "De Hub kan de versie van de radiochip niet lezen en biedt daarom geen update aan."),
    "failed": ("The last update of the radio chip did not work. The radio chip runs its old software again.",
               "De laatste update van de radiochip is niet gelukt. De radiochip draait zijn oude software weer."),
    "not_now": ("The Hub is busy with something else right now. Update the radio chip when that is done.",
                "De Hub is nu met iets anders bezig. Werk de radiochip bij als dat klaar is."),
    "unavailable": ("The Hub cannot update the radio chip right now. Restart the Hub.",
                    "De Hub kan de radiochip nu niet bijwerken. Start de Hub opnieuw."),
    "available": ("New software is ready for the radio chip.", "Er staat nieuwe software klaar voor de radiochip."),
    "installing": ("The radio chip is getting its new software.", "De radiochip krijgt zijn nieuwe software."),
    "done": ("The radio software is up to date.", "De radiosoftware is bij."),
    "current": ("The radio software is up to date.", "De radiosoftware is bij."),
}


def hub_version_of(text):
    """(major, minor, patch) of the Hub's own version text, or None (an unreadable version fails the rule closed)."""
    match = HUB_VERSION.fullmatch(text) if isinstance(text, str) else None
    return tuple(int(part) for part in match.groups()) if match else None


def _version(value):
    return value if isinstance(value, str) and CHIP_VERSION.fullmatch(value) else None


def software_facts(status):
    """The Hub's own statement about the chip's software (``software`` of ``GET /status/radio``): {"state", "chip_version",
    "stored_version", "can_install", "progress"}, or None on a Hub without it (1.4.12) or an unreadable object."""
    software = status.get("software") if isinstance(status, dict) else None
    if not isinstance(software, dict):
        return None
    state = software.get("state")
    progress = software.get("progress")
    return {"state": state if state in STATES else None,
            "chip_version": _version(software.get("chip_version")),
            "stored_version": _version(software.get("stored_version")),
            "can_install": software.get("can_install") is True,
            "progress": progress if type(progress) is int and 0 <= progress <= 100 else None}


def radio_facts(status):
    """What a ``GET /status/radio`` says that this entity uses: {"fitted", "version", "build_id", "update", "error", "software"},
    each None when the Hub does not say it (a value is never made up). The chip's version text is the Hub's own cut: printable
    ASCII only."""
    if not isinstance(status, dict):
        return None
    version = status.get("version")
    version = version if isinstance(version, str) and 0 < len(version) <= 32 and version.isprintable() else None
    build = status.get("build_id")
    update = status.get("update") if isinstance(status.get("update"), dict) else {}
    error = update.get("error")
    return {"fitted": status.get("fitted") is True,
            "version": version,
            "build_id": build if isinstance(build, str) and BUILD_ID.fullmatch(build) else None,
            "update": update.get("state") if isinstance(update.get("state"), str) else None,
            "error": error if isinstance(error, str) and re.fullmatch(r"[a-z0-9_]{1,48}", error) else None,
            "software": software_facts(status)}


def takes_firmware(facts):
    """The Hub reports a radio chip that takes software: fitted, and talking (its own version is known)."""
    return facts is not None and facts["fitted"] and (facts["version"] is not None
                                                      or (facts.get("software") or {}).get("chip_version") is not None)


class RadioFirmwareUpdate(UpdateEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "radio_firmware"  # "Radio chip software" (EN) / "Software van de radiochip" (NL)
    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_supported_features = UpdateEntityFeature.INSTALL | UpdateEntityFeature.PROGRESS

    def __init__(self, hass, entry, facts):
        self.hass, self._entry = hass, entry
        prefix = entry.data[CONF_TOPIC_PREFIX]
        self._attr_unique_id = f"{prefix}_radio_firmware"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, prefix)})
        self._facts = None
        self._lock = asyncio.Lock()
        self._installing = False
        self._read_at = None
        self._attr_installed_version = None
        self._attr_latest_version = None
        self._attr_release_url = None
        self._take(facts)

    # -- what the entity says --------------------------------------------------------------------------------------
    def _take(self, facts):
        """Show what the Hub says. The Hub decides: the version on the chip, the version in the radio compartment (an update
        only when the Hub says it can be installed), the state. A value the Hub does not give keeps the last one known."""
        if facts is None:
            return
        self._facts = facts
        software = facts.get("software")
        chip = (software or {}).get("chip_version") or facts.get("version")
        if chip is not None:
            self._attr_installed_version = chip
        installed = self._attr_installed_version
        stored = (software or {}).get("stored_version")
        self._attr_latest_version = stored if software and software["can_install"] and stored else installed
        state = (software or {}).get("state")
        self._attr_in_progress = self._installing or state == "installing"
        self._attr_update_percentage = software["progress"] if software and state == "installing" else None
        language = getattr(getattr(self.hass, "config", None), "language", None)
        index = 1 if str(language or "en").split("-")[0].lower() == "nl" else 0
        self._attr_release_summary = TEXTS[state][index] if state in TEXTS else None

    @property
    def extra_state_attributes(self):
        if not self._facts:
            return {}
        attributes = {"radio_build_id": self._facts.get("build_id"), "radio_update_state": self._facts.get("update"),
                      "radio_update_error": self._facts.get("error")}
        software = self._facts.get("software")
        if software:
            attributes["radio_software_state"] = software["state"]
        return attributes

    async def _sign_in(self, client, waits=()):
        """The stored password, never one the Hub refused before (the integration's one latch, e32_access)."""
        from .e32_access import mark_rejected, password_rejected, report_password
        password = self._entry.data[CONTROLLER_PASSWORD]
        if password_rejected(self.hass, self._entry, password):
            raise ControllerLoginRejected()
        try:
            if waits:
                await async_login_waiting(client, password, waits)
            else:
                await client.async_login(password)
        except ControllerLoginRejected:
            mark_rejected(self.hass, self._entry, password)
            raise
        report_password(self.hass, self._entry, getattr(client, "default_password", None))

    def _client(self):
        return main.ControllerClient(self._entry.data[CONTROLLER_ADDRESS])

    async def _read(self):
        """The radio chip's status; a read that fails keeps what was known."""
        try:
            async with self._client() as client:
                await self._sign_in(client)
                facts = radio_facts(await client.async_radio_status())
        except ControllerLoginRejected:
            return
        except (ControllerLinkError, TimeoutError, aiohttp.ClientError) as err:
            _LOGGER.debug("Emthera: the radio chip's status was not read (%s)", err)
            return
        finally:
            self._read_at = _monotonic()
        self._take(facts)

    async def async_refresh(self, _now=None):
        """Read what the Hub says about the chip's software. Nothing is asked of the update website."""
        if self._lock.locked():
            return
        if self.hass is None:
            return  # not added by Home Assistant (disabled in the entity registry): no read and no request
        await self._read()
        if is_added(self):
            self.async_write_ha_state()

    def _due(self):
        """Does the short rhythm read now? Every minute while the Hub works on the chip's software (``installing``,
        ``preparing``, ``starting``); every ten minutes while an offer only waits (``can_install``); never when nothing is going on
        (what is shown may change within minutes, also by an update made on the Hub's own page)."""
        software = (self._facts or {}).get("software")
        if not software:
            return False
        if software["state"] in ("installing", "preparing", "starting"):
            return True
        return software["can_install"] and (self._read_at is None or _monotonic() - self._read_at >= OFFER_EVERY_S)

    async def async_refresh_if_active(self, _now=None):
        if self._due():
            await self.async_refresh()

    # -- install ---------------------------------------------------------------------------------------------------
    @staticmethod
    def _error(key, **placeholders):
        if placeholders.get("error"):
            log_failure(key, placeholders["error"])
        return HomeAssistantError(translation_domain=DOMAIN, translation_key=key,
                                  translation_placeholders=placeholders or None)

    async def async_install(self, version, backup, **kwargs):
        async with self._lock:
            await self._read()   # what the Hub says now, not what it said six hours ago
            software = (self._facts or {}).get("software")
            if software is None:
                raise self._error("radio_hub_update_first")   # a Hub on 1.4.12 knows no such step
            if not software["can_install"] or (version is not None and version != self._attr_latest_version):
                raise self._error("radio_not_now" if software["state"] == "not_now" else
                                  "radio_busy" if software["state"] in ("installing", "preparing") else "radio_release_unknown")
            want = software["stored_version"]
            self._installing = True
            self._attr_in_progress = True
            self.async_write_ha_state()
            try:
                try:
                    async with self._client() as client:
                        await self._sign_in(client, SESSION_WAITS)
                        await client.async_radio_update()
                except RadioActionRejected as err:
                    _LOGGER.warning("Emthera: the Hub did not start the radio chip update (%s)", err.error)
                    raise self._error(REFUSALS.get(err.error, "radio_refused"), error=err.error) from None
                except (ControllerLinkError, TimeoutError, aiohttp.ClientError) as err:
                    raise self._error("radio_refused", error=str(err) or type(err).__name__) from None
                # The Hub puts the stored software on the chip; follow its state until the chip runs it. A "failed" state or a chip
                # that does not run is judged only after the Hub was seen busy with the ask (the state from before the ask counts
                # for nothing), or after GRACE_POLLS reads.
                picked_up = False
                for poll in range(INSTALL_WAIT_S // POLL_S):
                    await asyncio.sleep(POLL_S)
                    try:
                        async with self._client() as client:
                            await self._sign_in(client)
                            facts = radio_facts(await client.async_radio_status())
                    except ControllerLoginRejected:
                        raise
                    except (ControllerLinkError, TimeoutError, aiohttp.ClientError):
                        continue
                    if facts is None:
                        continue
                    self._take(facts)
                    self.async_write_ha_state()
                    now = facts.get("software")
                    if now is None:
                        continue
                    if now["state"] == "installing":
                        picked_up = True
                    if now["state"] in ("done", "current") and now["chip_version"] == want:
                        return
                    if now["state"] in ("failed", "chip_not_running") and (picked_up or poll + 1 >= GRACE_POLLS):
                        raise self._error("radio_install_failed" if now["state"] == "failed" else "radio_chip_not_running")
                raise self._error("radio_not_confirmed")
            except ControllerLoginRejected:
                raise self._error("radio_refused", error="controller_auth_failed") from None
            finally:
                self._installing = False
                self._take(self._facts)
                self.async_write_ha_state()


async def async_setup_radio_update(hass, entry, async_add_entities, **add_options):
    """Create the radio update entity when (and only when) the Hub reports a radio chip that takes firmware. Looked at once
    now and then every six hours until the entity exists; a device without the route (the old gateway), without a chip or
    with a silent one gets nothing, and the main Firmware entity is not involved."""
    if not entry.data.get(CONTROLLER_ADDRESS) or not entry.data.get(CONTROLLER_PASSWORD):
        return
    state = {"entity": None, "busy": False}

    async def look(_now=None):
        if state["entity"] is not None or state["busy"]:
            return
        state["busy"] = True
        try:
            probe = RadioFirmwareUpdate(hass, entry, None)
            async with probe._client() as client:
                await probe._sign_in(client)
                facts = radio_facts(await client.async_radio_status())
        except Exception as err:  # noqa: BLE001 - no route, no chip, no answer: no entity, never an error in the log
            _LOGGER.debug("Emthera: no radio chip that takes firmware (%s)", type(err).__name__)
            return
        finally:
            state["busy"] = False
        if not takes_firmware(facts):
            return
        entity = state["entity"] = RadioFirmwareUpdate(hass, entry, facts)
        async_add_entities([entity], **add_options)
        entry.async_on_unload(async_track_time_interval(hass, entity.async_refresh, CHECK_INTERVAL))
        entry.async_on_unload(async_track_time_interval(hass, entity.async_refresh_if_active, ACTIVE_INTERVAL))
        hass.async_create_task(entity.async_refresh())

    hass.async_create_task(look())
    entry.async_on_unload(async_track_time_interval(hass, look, CHECK_INTERVAL))
