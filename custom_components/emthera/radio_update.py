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

Home Assistant asks the update website nothing and sends the Hub no file for the chip any more.

The entity exists while the Hub speaks about its radio chip's software (``fitted`` and the object ``software``), whatever the chip
does: on the Hub ``fitted`` is a fact of the board, and a chip that is silent, blank or broken is ``chip_not_running`` (1.4.14; before,
such a chip gave no entity after a reload, and Home Assistant called the one it knew removable). Its version is then the last one
known, also from before a restart of Home Assistant, else the word "unknown": Home Assistant's window shows no sentence at all
for an update entity whose state is Unknown.

Where there is nothing to say no entity exists, and one an earlier load left in the registry is removed: the old gateway (no
such route), a board without the chip (``fitted`` false), and a Hub on 1.4.12, which says nothing about the software: Home Assistant
would call that "Up-to-date". It comes by itself with the next look after the Hub was updated.

Above that sentence Home Assistant writes "Up-to-date" whenever the two versions are the same, and here they are the same whenever the
Hub offers nothing. So the word there is this integration's own while the Hub does not say that the chip is up to date: the entity then
has another translation key, with a word of its own for that state (``word_key``, 1.4.14). The state itself stays "off".

A chip that keeps not running gets, on a Hub that uses Zigbee, an item in Repairs (``NotRunning``, 1.4.14): not on one look, but when
a second one, ten minutes later, says it again; until the chip runs, the Hub is then asked every ten minutes. ``software.state`` names one thing at a time:
behind ``prepare_failed``, ``prepare_blocked`` and ``unavailable`` the chip can stand still too. There the Hub's own word about
the chip decides (``state`` of the answer, ``chip_word``).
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
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval

from .entity_guard import is_added
from . import firmware_update as main
from .const import CONF_TOPIC_PREFIX, DOMAIN
from .failure_log import log_failure
from .controller_link import (ControllerLinkError, ControllerLoginRejected, RadioActionRejected, SESSION_WAITS,
                              async_login_waiting)
from .controller_setup_flow import CONTROLLER_ADDRESS, CONTROLLER_PASSWORD
from .update_picture import Mark
from .zigbee_devices import in_use

_LOGGER = logging.getLogger(__name__)
CHECK_INTERVAL = timedelta(hours=6)
ACTIVE_INTERVAL = timedelta(seconds=60)   # the tick of the short rhythm; it reads only when something is going on (never when idle)
OFFER_EVERY_S = 600    # an offer that only waits (``can_install``, nothing busy) or a chip that does not run: looked at every ten minutes
GRACE_POLLS = 12       # a "failed" state or a chip that does not run counts after an install only once the Hub was seen busy, or after this many reads
_monotonic = time.monotonic
INSTALL_WAIT_S = 600   # route R (the Hub's flasher) and route U (the chip itself) both end well inside ten minutes
POLL_S = 5
# The Hub's own version as its tag or plain text gives it: "v1.4.6-hub", "1.2.0", "v1.2.0+build" (the firmware's own rule).
HUB_VERSION = re.compile(r"v?(\d{1,5})\.(\d{1,5})\.(\d{1,5})(?:[-+].*)?")
BUILD_ID = re.compile(r"0x[0-9A-F]{8}")
CHIP_VERSION = re.compile(r"\d{1,5}\.\d{1,5}\.\d{1,5}")
UNKNOWN = ("unknown", "onbekend")  # the version while the Hub has never said one
# The title, English and Dutch: the entity's own name. Home Assistant's page of updates prints it before the version (without it
# only the device and the version stood there), and does not translate it.
TITLE = ("Radio chip software", "Radiochip-software")
# The keys of software.state (A13-KOPPELVLAK-1413 hoofdstuk 2); a key this version does not know is read as "no statement".
STATES = ("not_fitted", "installing", "preparing", "prepare_failed", "prepare_blocked", "starting", "chip_not_running", "failed",
          "chip_version_unknown", "not_now", "unavailable", "available", "done", "current")
# The refusals of POST /radio/update (hoofdstuk 5) -> the translated error (exceptions.<key>); every other code is "refused".
REFUSALS = {"route_running": "radio_busy", "staging": "radio_staging", "gate_closed": "radio_not_now",
            "not_newer": "radio_not_newer", "nothing_to_install": "radio_up_to_date",
            "chip_version_unknown": "radio_chip_version_unknown", "zigbee_starting": "radio_zigbee_starting"}
# The states the Hub gives only of a chip that runs (src/radio/RadioSoftwareStatus.h).
RUNNING = ("current", "done", "available", "not_now", "failed", "chip_version_unknown")
UP_TO_DATE = ("current", "done")   # the only two states in which the Hub says that the chip is up to date
NOT_RUNNING_ISSUE = "e32_radio_not_running"
# The states the Hub looks at before it looks at the chip; the item then has words of its own (issues.<NOT_RUNNING_ISSUE>_<state>).
HIDING = ("prepare_failed", "prepare_blocked", "unavailable")
# ``state`` of the answer itself (src/radio/RadioOrchestratorStatus.h) that says the chip is not there or does not work. Not
# ``version``: a chip that fell silent leaves it. ``needs_install`` is the usual word for such a chip when nothing usable is stored;
# after a failed check the Hub leaves it for one round beside a chip that runs, but then it gives ``software.chip_version`` too, as
# it does only of a chip that runs. The same rule as the Hub's own page (data/html/radio.js, CAN_HIDE_DOWN and CHIP_DOWN).
STILL = ("absent", "incompatible", "failed", "no_radio_chip", "needs_install")
INSTALL_ERRORS = ("radio_busy", "radio_staging", "radio_not_now", "radio_not_newer", "radio_up_to_date", "radio_chip_version_unknown", "radio_zigbee_starting",
                  "radio_refused", "radio_install_failed", "radio_chip_not_running", "radio_not_confirmed", "radio_hub_update_first", "radio_release_unknown")
# What a person reads under the entity (release_summary) per ``software.state``, English and Dutch: the Hub's own sentences
# (A13-BLOK-LIJST-VOORAF-1413, chapter 3; the page "Software update" of the Hub), word for word. Where the Hub has a button or a
# link of its own ("Opnieuw proberen", "Radiochip herstellen"), the sentence says in plain words that it is done on the Hub.
# ``chip_version_unknown``, ``unavailable`` and ``prepare_failed`` say that it is not known whether the chip is up to date (1.4.14), and
# are the Hub's meaning in other words.
TEXTS = {
    "starting": ("The radio chip is starting.", "De radiochip start op."),
    "preparing": ("The Hub is getting the new radio software ready.", "De Hub zet de nieuwe radiosoftware klaar."),
    "prepare_failed": ("The Hub could not prepare the new radio software. The radio chip may therefore not be updated. Try again on the Hub.",
                       "De Hub kon de nieuwe radiosoftware niet klaarzetten. De radiochip is daardoor misschien niet bijgewerkt. "
                       "Probeer het opnieuw op de Hub."),
    "prepare_blocked": ("The Hub did not get this update's radio software ready, because newer radio software was stored before.",
                        "De Hub heeft de radiosoftware van deze update niet klaargezet, omdat er eerder nieuwere radiosoftware stond."),
    "chip_not_running": ("The radio chip is not running. The Hub tries to repair it; if that does not work, repair it yourself on the Hub.",
                         "De radiochip draait niet. De Hub probeert hem te herstellen; lukt dat niet, herstel hem dan zelf op de Hub."),
    "chip_version_unknown": ("It is not known whether the radio chip is up to date. The Hub cannot read its version. Restart the Hub.",
                             "Of de radiochip bij is, is niet bekend: de Hub kan zijn versie niet lezen. Start de Hub opnieuw."),
    "failed": ("The last update of the radio chip did not work. The radio chip runs its old software again.",
               "De laatste update van de radiochip is niet gelukt. De radiochip draait zijn oude software weer."),
    "not_now": ("The Hub is busy with something else right now. Update the radio chip when that is done.",
                "De Hub is nu met iets anders bezig. Werk de radiochip bij als dat klaar is."),
    "unavailable": ("It is not known whether the radio chip is up to date. The Hub cannot update it now. Restart the Hub.",
                    "Of de radiochip bij is, is niet bekend. De Hub kan hem nu niet bijwerken. Start de Hub opnieuw."),
    # 1.4.14: what the chip is and what an update means for the house (the Hub's own sentence, ui-messages-radio.js: the chip is for
    # Zigbee only, the Hub connects to the Bluetooth valves itself). No duration: nothing states one.
    "available": ("New software is ready for the radio chip, the part of the Hub for Zigbee. While the radio chip is updated, Zigbee "
                  "devices do not work. Bluetooth valves and the heating carry on.",
                  "Er staat nieuwe software klaar voor de radiochip, het deel van de Hub voor Zigbee. Tijdens de update werken je "
                  "Zigbee-apparaten niet. Je Bluetooth-kranen en de verwarming gaan gewoon door."),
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


def _plain(text):
    """The version in the chip's own text ("c6-1.2.0"), as ``software`` writes it ("1.2.0"); None for any other text."""
    return _version(text.removeprefix("c6-")) if isinstance(text, str) else None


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


def chip_word(status):
    """What the Hub says of the chip itself, whatever its software's state: "running", "still", or None (it starts, gets its software,
    or the Hub does not say)."""
    state = status.get("state")
    if state == "running":
        return "running"
    software = status.get("software")
    given = software.get("chip_version") if isinstance(software, dict) else None
    return "still" if state in STILL and given in (None, "") else None


def radio_facts(status):
    """What a ``GET /status/radio`` says that this entity uses: {"fitted", "chip", "version", "build_id", "update", "error",
    "software"}, each None when the Hub does not say it (a value is never made up). The chip's version text is the Hub's own cut: printable
    ASCII only. None: not an answer about the radio chip."""
    if not isinstance(status, dict) or type(status.get("fitted")) is not bool:
        return None
    version = status.get("version")
    version = version if isinstance(version, str) and 0 < len(version) <= 32 and version.isprintable() else None
    build = status.get("build_id")
    update = status.get("update") if isinstance(status.get("update"), dict) else {}
    error = update.get("error")
    return {"fitted": status.get("fitted") is True,
            "chip": chip_word(status),
            "version": version,
            "build_id": build if isinstance(build, str) and BUILD_ID.fullmatch(build) else None,
            "update": update.get("state") if isinstance(update.get("state"), str) else None,
            "error": error if isinstance(error, str) and re.fullmatch(r"[a-z0-9_]{1,48}", error) else None,
            "software": software_facts(status)}


def takes_firmware(facts):
    """The Hub has a radio chip and speaks about its software, whatever the chip does now."""
    return facts is not None and facts["fitted"] and facts["software"] is not None and facts["software"]["state"] != "not_fitted"


def stands_still(facts):
    """Does the Hub say that the chip does not run? One rule, for the item in Repairs and for the word above the sentence."""
    software = facts["software"]
    return software["state"] == "chip_not_running" or software["state"] in HIDING and facts.get("chip") == "still"


def word_key(facts):
    """The translation key of the entity (translations, entity.update.<key>): which word stands above the sentence while Home Assistant
    offers no update. "Up-to-date" only when the Hub says so, or when what it offers was skipped."""
    software = (facts or {}).get("software")
    if software is not None and stands_still(facts):
        return "radio_firmware_not_running"   # first: whatever else the Hub says of a chip that stands still
    if software is None or software["can_install"] or software["state"] in UP_TO_DATE:
        return "radio_firmware"
    return "radio_firmware_not_known"


class NotRunning:
    """The item in Repairs of a radio chip that does not run: raised when a look says it at least ten minutes after the first one
    that did, with none in between that showed a chip that runs. A chip that starts or gets its software neither raises it nor
    takes it away; a chip that runs takes it away. Only on a Hub that uses Zigbee: since 1.4.14 the chip does nothing else, so without
    Zigbee there is no item and an open one goes; until the Hub has said it, nothing is raised or taken away. It stays through a reload, so an item you ignored stays ignored. ``stopped``: this
    load ended or its entity was disabled; an answer that still comes says nothing."""

    def __init__(self, hass, entry):
        self.hass, self.since, self.stopped = hass, None, False
        self.entry_id = getattr(entry, "entry_id", None)
        self.issue_id = f"{NOT_RUNNING_ISSUE}_{self.entry_id}"

    @property
    def zigbee(self):
        """Does this Hub use Zigbee? None while it has not said it (hub_reads.py asks it)."""
        return in_use(self.hass.data.get(DOMAIN, {}).get(self.entry_id, {}).get("heating_hub"))

    @property
    def shown(self):
        issue = ir.async_get(self.hass).async_get_issue(DOMAIN, self.issue_id)
        return issue is not None and issue.active

    @property
    def open(self):
        """Is there something to look at again: a first look that said it, or the item itself?"""
        return self.since is not None or self.shown

    def heard(self, facts, at, judge=True):
        """What a look at ``at`` said; without ``judge`` (while an install is followed) it raises nothing."""
        software = (facts or {}).get("software")
        if software is None or self.stopped:
            return
        state, hiding = software["state"], software["state"] in HIDING
        if stands_still(facts):
            zigbee = self.zigbee
            if zigbee is False:
                self.clear()
            elif self.since is None:
                self.since = at
            elif zigbee and judge and at - self.since >= OFFER_EVERY_S:
                ir.async_create_issue(self.hass, DOMAIN, self.issue_id, is_fixable=False, is_persistent=False,
                                      severity=ir.IssueSeverity.WARNING,
                                      translation_key=f"{NOT_RUNNING_ISSUE}_{state}" if hiding else NOT_RUNNING_ISSUE)
        elif software["chip_version"] or state in RUNNING or hiding and facts.get("chip") == "running":
            self.clear()

    def clear(self):
        self.since = None
        ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)


class RadioFirmwareUpdate(Mark, UpdateEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "radio_firmware"  # "Radio chip software" (EN) / "Radiochip-software" (NL); see word_key
    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_supported_features = UpdateEntityFeature.INSTALL | UpdateEntityFeature.PROGRESS

    def __init__(self, hass, entry, facts, not_running=None):
        self.hass, self._entry = hass, entry
        self._not_running = not_running or NotRunning(hass, entry)
        prefix = entry.data[CONF_TOPIC_PREFIX]
        self._attr_unique_id = f"{prefix}_radio_firmware"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, prefix)})
        self._facts = None
        self._lock = asyncio.Lock()
        self._reading = asyncio.Lock()  # one question to the Hub at a time
        self._installing = False
        self._read_at = None
        self._gone = None  # what to do when the Hub has nothing to say about the chip any more (async_setup_radio_update)
        self._disabled = None  # what to do when a person disables this entity (async_setup_radio_update)
        self._version = None  # the chip's last known version
        self._attr_installed_version = None
        self._attr_latest_version = None
        self._attr_release_url = None
        self._take(facts)

    async def async_added_to_hass(self):
        """The version from before the restart, while the Hub does not say one (a chip that does not run)."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if self._version is None and last is not None:
            self._version = _plain(last.attributes.get("installed_version"))
            self._take(self._facts)

    def _show(self):
        """Write the state, and before it the word that belongs to it: the frontend takes the translation key from the registry.
        Not for an entity Home Assistant did not add, and not for one it took away (disabled, or this load ended) while an install
        still asks the Hub: that one keeps its ``hass``, and its word would go over that of the entity after a reload."""
        if is_added(self) and not self._not_running.stopped:
            registry = er.async_get(self.hass)
            kept = registry.async_get(self.entity_id)
            if kept is not None and kept.translation_key != self._attr_translation_key:
                registry.async_update_entity(self.entity_id, translation_key=self._attr_translation_key)
            self.async_write_ha_state()

    async def async_will_remove_from_hass(self):
        """Home Assistant takes a disabled entity away without loading the integration again: then nothing is asked any more.
        A reload or another entity id also comes here, and changes nothing."""
        await super().async_will_remove_from_hass()
        if self._disabled is not None and self.registry_entry is not None and self.registry_entry.disabled:
            self._disabled()

    # -- what the entity says --------------------------------------------------------------------------------------
    def _take(self, facts):
        """Show what the Hub says. The Hub decides: the version on the chip, the version in the radio compartment (an update
        only when the Hub says it can be installed, or installs it now), the state. A value the Hub does not give keeps the last
        one known."""
        if facts is None:
            return
        self._facts = facts
        language = getattr(getattr(self.hass, "config", None), "language", None)
        index = 1 if str(language or "en").split("-")[0].lower() == "nl" else 0
        software = facts.get("software")
        self._version = (software or {}).get("chip_version") or _plain(facts.get("version")) or self._version
        self._attr_title = TITLE[index]
        self._attr_installed_version = installed = self._version or UNKNOWN[index]
        stored = (software or {}).get("stored_version")
        state = (software or {}).get("state")
        # While it installs the Hub offers nothing (``can_install`` false), but what it installs is the newest version. Without
        # a known version there is nothing to compare: then only what the Hub offers.
        offered = software and (software["can_install"] or (state == "installing" and self._version))
        self._attr_latest_version = stored if offered and stored else installed
        self._attr_in_progress = self._installing or state == "installing"
        self._attr_update_percentage = software["progress"] if software and state == "installing" else None
        self._attr_release_summary = TEXTS[state][index] if state in TEXTS else None
        self._attr_translation_key = word_key(facts)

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
        """The radio chip's status, or None; a read that fails keeps what was known. An install waits for a read that is open."""
        async with self._reading:
            return await self._read_now()

    async def _read_now(self):
        try:
            async with self._client() as client:
                await self._sign_in(client)
                facts = radio_facts(await client.async_radio_status())
        except ControllerLoginRejected:
            return None
        except (ControllerLinkError, TimeoutError, aiohttp.ClientError) as err:
            _LOGGER.debug("Emthera: the radio chip's status was not read (%s)", err)
            return None
        finally:
            self._read_at = _monotonic()
        self._take(facts)
        self._not_running.heard(facts, self._read_at, judge=not self._lock.locked())
        return facts

    async def async_refresh(self, _now=None):
        """Read what the Hub says about the chip's software. Nothing is asked of the update website."""
        if self._lock.locked() or self._reading.locked() or self._not_running.stopped:
            return
        if self.hass is None:
            self._not_running.clear()
            return  # not added by Home Assistant (disabled in the entity registry): no read and no request
        facts = await self._read()
        if self._not_running.stopped:
            return
        if facts is not None and not takes_firmware(facts) and self._gone is not None:
            self._gone()   # the Hub was put back to a version that says nothing about it
            return
        self._show()

    def _due(self):
        """Does the short rhythm read now? Every minute while the Hub works on the chip's software (``installing``,
        ``preparing``, ``starting``); every ten minutes while an offer only waits (``can_install``) or the chip does not run
        (``NotRunning``, 1.4.14); never when nothing is going on (what is shown may change within minutes, also by an update made
        on the Hub's own page)."""
        software = (self._facts or {}).get("software")
        if not software:
            return False
        if software["state"] in ("installing", "preparing", "starting"):
            return True
        return (self._read_at is None or _monotonic() - self._read_at >= OFFER_EVERY_S) and (
            software["can_install"] or self._not_running.open)

    async def async_refresh_if_active(self, _now=None):
        if self._due():
            await self.async_refresh()

    # -- install ---------------------------------------------------------------------------------------------------
    @staticmethod
    def _error(key, **placeholders):
        if placeholders.get("error"):
            log_failure(key, placeholders["error"])
        if placeholders.get("error") == "controller_no_own_password":
            from .room_plan import link_error
            return link_error(placeholders["error"])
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
            self._show()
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
                    self._read_at = _monotonic()
                    self._not_running.heard(facts, self._read_at, judge=False)
                    self._show()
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
                self._show()


async def async_setup_radio_update(hass, entry, async_add_entities, **add_options):
    """Create the radio update entity when (and only when) the Hub speaks about its radio chip's software. Looked at once
    now and then every six hours until the entity exists; without it (the old gateway, no chip, a Hub on 1.4.12) nothing is
    created and a leftover in the registry goes. An answer that did not come removes nothing."""
    if not entry.data.get(CONTROLLER_ADDRESS) or not entry.data.get(CONTROLLER_PASSWORD):
        return
    state = {"entity": None, "busy": False, "rhythms": []}
    not_running = NotRunning(hass, entry)

    def stop_rhythms():
        while state["rhythms"]:
            state["rhythms"].pop()()

    def disabled():
        stop_rhythms()
        not_running.clear()
        not_running.stopped = True

    def gone():
        stop_rhythms()
        not_running.clear()
        state["entity"] = None
        registry = er.async_get(hass)
        entity_id = registry.async_get_entity_id("update", DOMAIN, f"{entry.data[CONF_TOPIC_PREFIX]}_radio_firmware")
        if entity_id is not None:
            registry.async_remove(entity_id)

    async def look(_now=None):
        if state["entity"] is not None or state["busy"] or not_running.stopped:
            return
        state["busy"] = True
        try:
            probe = RadioFirmwareUpdate(hass, entry, None)
            async with probe._client() as client:
                await probe._sign_in(client)
                facts = radio_facts(await client.async_radio_status())
        except Exception as err:  # noqa: BLE001 - no route, no answer: no entity, never an error in the log
            _LOGGER.debug("Emthera: no radio chip that takes firmware (%s)", type(err).__name__)
            if isinstance(err, ControllerLinkError) and str(err) == "controller_update_required" and not not_running.stopped:
                gone()   # the device has no such route
            return
        finally:
            state["busy"] = False
        if facts is None or not_running.stopped:
            return   # no answer, or this load ended while the question was open: no clock may start any more
        if not takes_firmware(facts):
            gone()
            return
        entity = state["entity"] = RadioFirmwareUpdate(hass, entry, facts, not_running)
        not_running.heard(facts, _monotonic())
        entity._gone, entity._disabled = gone, disabled
        async_add_entities([entity], **add_options)
        state["rhythms"] = [async_track_time_interval(hass, entity.async_refresh, CHECK_INTERVAL),
                            async_track_time_interval(hass, entity.async_refresh_if_active, ACTIVE_INTERVAL)]
        hass.async_create_task(entity.async_refresh())

    async def look_while_shown(_now=None):
        """The Hub did not answer at this load while the item of an earlier load stands: not six hours until the next look."""
        if state["entity"] is None and not_running.shown:
            await look()

    def unload():
        stop_rhythms()
        not_running.stopped = True
        if getattr(entry, "disabled_by", None) is not None:
            not_running.clear()

    hass.async_create_task(look())
    entry.async_on_unload(async_track_time_interval(hass, look, CHECK_INTERVAL))
    entry.async_on_unload(async_track_time_interval(hass, look_while_shown, timedelta(seconds=OFFER_EVERY_S)))
    entry.async_on_unload(unload)
