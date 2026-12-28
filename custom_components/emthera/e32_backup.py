"""Daily backups of the E32 settings in Home Assistant, and restoring one (1.0).

Home Assistant fetches the E32's own backup file (POST /config/backup, the same
route as the Backup and restore panel on the E32 page) once a day, and once
shortly after a start when the last backup is older than 24 hours. The file
holds network and time, MQTT and the Home Assistant link, the room plan with
the week programs, the Bluetooth sensors, the flow options and the boiler
model. Passwords and Bluetooth keys travel inside it as one sealed box
(AES-128-CCM, PBKDF2-SHA256), sealed by the E32 with a random passphrase that
Home Assistant generates once per installation and keeps in the entry
(``backup_passphrase``). The Wi-Fi and web passwords are never in a backup.

The files live in one Store per installation under ``.storage``, so Home
Assistant's own backups contain them too: the newest backup of each of the last
7 days, plus the newest one made right before a restore. A Repairs issue appears
when no backup succeeded for 3 days and goes with the next success.

A restore (Configure -> Advanced -> Restore settings to this E32,
e32_backup_flow.py) first lets the E32 check the file and show what changes,
then applies exactly what was checked. The E32 restores the rooms in the mode
of the backup (E32 rc.2; older firmware always in shadow mode), never with the
takeover confirmation, and refuses while it controls the boiler or a boiler
test runs.

The passphrase, the E32 password and the secrets never reach a log, an error
message, the diagnostics download or an entity attribute.

Every sign-in here (the daily backup, a check, a restore and the wait for the
restarted E32) passes the integration's session gate (controller_link.SessionGate,
1.4.2): together with the room-plan link and the firmware entity, Home Assistant
never holds more than two of the E32's four web sessions.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import timedelta
import json
import logging
import re
import secrets

from homeassistant.core import callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .controller_link import BackupRejected, ControllerClient, ControllerLinkError, ControllerLoginRejected

_LOGGER = logging.getLogger(__name__)

STORE_VERSION = 1
FORMAT = "openthermostat-e32-backup"
# The entry data key of the random passphrase that seals the secrets in every backup.
PASSPHRASE = "backup_passphrase"
STATE_KEY = "e32_backups"
# hass.data state key: the entry data a passphrase-only save produced (no reload).
PASSPHRASE_ONLY_UPDATE = "backup_passphrase_data"
KINDS = ("daily", "manual", "pre_restore")
KEEP_DAYS = 7
BACKUP_AGE = timedelta(hours=24)
# How often Home Assistant looks whether a backup is due (and retries after a failure).
CHECK_INTERVAL = timedelta(hours=1)
# After a start: give the E32 link a moment before the first look.
START_DELAY = 120
ISSUE = "e32_backup_failing"
ISSUE_AFTER = timedelta(days=3)
# After a restore that restarts the E32: how long Home Assistant waits for it to answer again.
RESTART_WAIT = 180
RESTART_POLL = 5
# When the E32 does not say: how long after an apply it restarts (ConfigBackupRoute.cpp restartDelayMs).
RESTART_DELAY = 10
_HEX64 = re.compile(r"[0-9a-f]{64}")
# An apply that failed with one of these never changed the E32: the request was not sent, or refused at the door.
_NOT_APPLIED = frozenset({"controller_request_invalid", "controller_auth_failed", "controller_update_required"})
_UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?\+00:00")


def _now():
    return dt_util.utcnow()


def issue_id(entry):
    return f"{ISSUE}_{entry.entry_id}"


def store_key(entry_id):
    return f"{DOMAIN}.e32_backups.{entry_id}"


def credentials(entry):
    """The stored E32 address and password, or None without a stored connection."""
    from .controller_setup_flow import CONTROLLER_ADDRESS, CONTROLLER_PASSWORD
    address, password = entry.data.get(CONTROLLER_ADDRESS), entry.data.get(CONTROLLER_PASSWORD)
    if type(address) is not str or not address or type(password) is not str or not password:
        return None
    return address, password


def valid_passphrase(value):
    return type(value) is str and 8 <= len(value) <= 64


def new_passphrase(entry):
    """The entry's passphrase, or a new random one (43 URL-safe characters, 256 bits)."""
    value = entry.data.get(PASSPHRASE)
    return value if valid_passphrase(value) else secrets.token_urlsafe(32)


@callback
def ensure_passphrase(hass, entry):
    """The entry's passphrase; generated and stored once (no reload, no plan review)."""
    value = entry.data.get(PASSPHRASE)
    if valid_passphrase(value):
        return value
    value = new_passphrase(entry)
    data = {**entry.data, PASSPHRASE: value}
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if state is not None:
        state[PASSPHRASE_ONLY_UPDATE] = (data, dict(entry.options))
    if not hass.config_entries.async_update_entry(entry, data=data) and state is not None:
        state.pop(PASSPHRASE_ONLY_UPDATE, None)
    return value


def passphrase_only_update(state, entry):
    """True (once) when the last entry change only added the backup passphrase."""
    pending = state.pop(PASSPHRASE_ONLY_UPDATE, None) if state is not None else None
    return pending is not None and pending == (dict(entry.data), dict(entry.options))


def _size(document):
    return len(json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode())


# The boards of the product, by the id a backup carries (the firmware's list, src/board/BoardBackup.h): "e32v2" is the
# gateway (every backup so far), "hub" the Hub. "otboard" is the Hub's older working name: a backup that says it is read
# exactly as one that says "hub" (the Hub no longer writes it). A backup of either board is a backup; what the restore does
# with a backup of the other board is the device's own rule (it says so in the check: from_other_board).
BOARDS = ("e32v2", "hub", "otboard")


def valid_document(document):
    return (type(document) is dict and document.get("format") == FORMAT
            and type(document.get("schema")) is int and document.get("board") in BOARDS
            and (document.get("secrets") is None or type(document.get("secrets")) is dict)
            and _size(document) <= 24576)


def _valid_record(record):
    return (type(record) is dict and type(record.get("id")) is str and re.fullmatch(r"[0-9a-f]{16}", record["id"])
            and record.get("kind") in KINDS and type(record.get("created")) is str
            and _UTC.fullmatch(record["created"]) is not None and type(record.get("size")) is int
            and valid_document(record.get("document")))


def _created(record):
    return dt_util.parse_datetime(record["created"])


def retained(records, keep=()):
    """The newest backup of each of the last KEEP_DAYS days, the newest pre-restore backup, and keep (ids)."""
    ordered = sorted(records, key=lambda r: r["created"], reverse=True)
    kept, days = [], set()
    for record in ordered:
        if record["id"] in keep:
            kept.append(record)
            continue
        if record["kind"] == "pre_restore":
            continue
        day = dt_util.as_local(_created(record)).date()
        if day in days or len(days) >= KEEP_DAYS:
            continue
        days.add(day)
        kept.append(record)
    before = next((r for r in ordered if r["kind"] == "pre_restore"), None)
    if before is not None and before not in kept:
        kept.append(before)
    return sorted(kept, key=lambda r: r["created"], reverse=True)


def _error_code(err):
    from .controller_link import BackupRejected
    if isinstance(err, BackupRejected):
        return err.error
    return str(err) if isinstance(err, ControllerLinkError) else "controller_unreachable"


@dataclass(frozen=True, slots=True)
class RestoreCheck:
    """What the E32 said about one stored backup: its summary and the fingerprint to apply."""
    record_id: str
    address: str = field(repr=False)
    password: str = field(repr=False)
    fingerprint: str = field(repr=False)
    summary: dict = field(repr=False)
    identity: str | None


def zigbee_names(value):
    """1.4.14: the answer's ``zigbee_devices`` as {"from": {key: device}, "to": {key: device}}, a device as
    zigbee_devices.shown_name takes it; None without (nothing changes for Zigbee, or an older Hub). The same key can be
    another device in "to" than in "from"."""
    if type(value) is not dict:
        return None
    return {side: {d["name"]: {"kind": d["kind"], "label": d.get("label") if type(d.get("label")) is str else "",
                               "number": d.get("kind_number") if type(d.get("kind_number")) is int else None}
                   for d in (value.get(side) if type(value.get(side)) is list else [])
                   if type(d) is dict and type(d.get("name")) is str and d.get("kind") in ("valve", "thermometer")}
            for side in ("from", "to")}


def _summary(value):
    """The E32's validate answer, checked (and nothing else from it)."""
    if (type(value) is not dict or value.get("valid") is not True or type(value.get("fingerprint")) is not str
            or _HEX64.fullmatch(value["fingerprint"]) is None or type(value.get("restart")) is not bool):
        raise ControllerLinkError("controller_response_invalid")
    lists = {key: value.get(key, []) for key in ("changes", "warnings", "reenter")}
    if (any(type(v) is not list for v in lists.values())
            or any(type(c) is not dict or type(c.get("section")) is not str or type(c.get("field")) is not str
                   for c in lists["changes"])
            or any(type(text) is not str for key in ("warnings", "reenter") for text in lists[key])):
        raise ControllerLinkError("controller_response_invalid")
    names = zigbee_names(value.get("zigbee_devices"))
    return {"restart": value["restart"], **lists, **({"zigbee_devices": names} if names else {})}


class E32Backups:
    """The backups of one installation: the Store, the schedule and the E32 requests."""

    def __init__(self, hass, entry):
        self.hass, self.entry = hass, entry
        # private: the file is readable by Home Assistant only (it holds the sealed secrets)
        self._store = Store(hass, STORE_VERSION, store_key(entry.entry_id), private=True)
        self._data = {"backups": [], "last_success": None, "last_attempt": None, "last_error": None, "since": None}
        self._lock = asyncio.Lock()
        self._listeners = []
        self._unsubscribe = []
        self._task = None

    # -- state ------------------------------------------------------------

    async def async_load(self):
        stored = await self._store.async_load()
        if type(stored) is dict:
            self._data["backups"] = retained([r for r in stored.get("backups") or [] if _valid_record(r)])
            for key in ("last_success", "last_attempt", "since"):
                if type(stored.get(key)) is str and _UTC.fullmatch(stored[key]):
                    self._data[key] = stored[key]
            if type(stored.get("last_error")) is str and re.fullmatch(r"[a-z0-9_]{1,48}", stored["last_error"]):
                self._data["last_error"] = stored["last_error"]
        if self._data["since"] is None:
            self._data["since"] = _now().isoformat()
            await self._store.async_save(self._data)

    def records(self):
        """The stored backups, newest first (each a dict; the document is not for display)."""
        return list(self._data["backups"])

    def record(self, record_id):
        return next((r for r in self._data["backups"] if r["id"] == record_id), None)

    @property
    def last_success(self):
        value = self._data["last_success"]
        return dt_util.parse_datetime(value) if value else None

    @property
    def last_error(self):
        return self._data["last_error"]

    @property
    def busy(self):
        return self._lock.locked()

    def add_listener(self, listener):
        self._listeners.append(listener)

        def remove():
            if listener in self._listeners:
                self._listeners.remove(listener)
        return remove

    def _changed(self):
        for listener in list(self._listeners):
            listener()

    # -- schedule ---------------------------------------------------------

    @callback
    def start(self):
        self._unsubscribe.append(async_call_later(self.hass, START_DELAY, self._tick))
        self._unsubscribe.append(async_track_time_interval(self.hass, self._tick, CHECK_INTERVAL))

    @callback
    def stop(self):
        for unsubscribe in self._unsubscribe:
            unsubscribe()
        self._unsubscribe.clear()
        if self._task is not None and not self._task.done():
            self._task.cancel()
        self._task = None

    def due(self, now=None):
        """A backup is due when the last good one is 24 hours old (or there is none)."""
        now = now or _now()
        last = self.last_success
        return last is None or now - last >= BACKUP_AGE

    @callback
    def _tick(self, _now_value=None):
        if self._task is not None and not self._task.done():
            return
        self._task = self.hass.async_create_background_task(self.async_scheduled(), "Emthera Hub backup")

    async def async_scheduled(self):
        """One scheduled look: back up when due; a failure waits for the next hourly look."""
        if not self.due() or self._lock.locked():
            self._update_issue()
            return
        try:
            await self.async_backup("daily")
        except ControllerLinkError:
            pass  # recorded (last_error) and shown by the sensor and Repairs

    # -- backups ----------------------------------------------------------

    def _client(self, address):
        return ControllerClient(address)

    async def _export(self, client):
        passphrase = ensure_passphrase(self.hass, self.entry)
        document, status = await client.async_config_backup({"action": "export", "passphrase": passphrase})
        if status != 200 or not valid_document(document):
            raise ControllerLinkError("controller_response_invalid")
        return document

    async def _keep(self, kind, document, keep=()):
        now = _now()
        record = {"id": secrets.token_hex(8), "kind": kind, "created": now.isoformat(),
                  "size": _size(document), "firmware": str(document.get("firmware") or "")[:64],
                  "secrets": document.get("secrets") is not None, "document": document}
        self._data["backups"] = retained([record, *self._data["backups"]], keep)
        self._data.update(last_success=record["created"], last_attempt=record["created"], last_error=None)
        await self._store.async_save(self._data)
        ir.async_delete_issue(self.hass, DOMAIN, issue_id(self.entry))
        self._changed()
        return record

    async def _failed(self, code):
        self._data.update(last_attempt=_now().isoformat(), last_error=code)
        await self._store.async_save(self._data)
        self._update_issue()
        self._changed()

    def _login_password(self, password):
        from .e32_access import password_rejected
        if password_rejected(self.hass, self.entry, password):
            raise ControllerLoginRejected()  # wait for the new password; Home Assistant asks for it

    async def _sign_in(self, client, password, *, stored):
        if stored:
            self._login_password(password)
        try:
            await client.async_login(password)
        except ControllerLoginRejected:
            if stored:  # one latch for every part of the entry (e32_access, R4-05)
                from .e32_access import mark_rejected
                mark_rejected(self.hass, self.entry, password)
            raise
        if stored:
            from .e32_access import report_password
            report_password(self.hass, self.entry, getattr(client, "default_password", None))

    async def async_backup(self, kind="manual"):
        """Fetch one backup from the stored E32 and keep it; raises ControllerLinkError."""
        stored = credentials(self.entry)
        if stored is None:
            raise ControllerLinkError("controller_password_required")
        address, password = stored
        async with self._lock:
            try:
                self._login_password(password)
                async with self._client(address) as client:
                    await self._sign_in(client, password, stored=True)
                    document = await self._export(client)
            except ControllerLinkError as err:
                code = _error_code(err)
                _LOGGER.debug("Hub settings backup failed (%s)", code)
                await self._failed(code)
                raise
            return await self._keep(kind, document)

    def _update_issue(self, now=None):
        now = now or _now()
        last = self.last_success or dt_util.parse_datetime(self._data["since"] or now.isoformat())
        if self._data["last_error"] is not None and now - last >= ISSUE_AFTER:
            ir.async_create_issue(self.hass, DOMAIN, issue_id(self.entry), is_fixable=False, is_persistent=False,
                                  severity=ir.IssueSeverity.WARNING, translation_key=ISSUE,
                                  translation_placeholders={"name": self.entry.title,
                                                            "last": self._last_text()})
        elif self.last_success is not None and now - self.last_success < ISSUE_AFTER:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id(self.entry))

    def _last_text(self):
        last = self.last_success
        return dt_util.as_local(last).strftime("%Y-%m-%d %H:%M") if last else "-"

    # -- restore ----------------------------------------------------------

    def _request(self, action, record, **extra):
        request = {"action": action, "backup": record["document"], **extra}
        # A stored backup is sealed with this installation's passphrase; an uploaded file (uploaded_record) carries the
        # one its owner gives, or none: the E32 then skips its passwords and keys and says so in its check.
        passphrase = record["passphrase"] if "passphrase" in record else ensure_passphrase(self.hass, self.entry)
        if record["document"].get("secrets") is not None and passphrase:
            request["passphrase"] = passphrase
        return request

    async def async_check(self, address, password, record_id, *, record=None):
        """Let the E32 at address check a stored backup (or ``record``, an uploaded file); returns a RestoreCheck."""
        if record is None:
            record = self.record(record_id)
        elif record.get("id") != record_id:
            record = None
        if record is None:
            raise ControllerLinkError("setup_changed")
        stored = credentials(self.entry)
        async with self._lock:
            async with self._client(address) as client:
                await self._sign_in(client, password, stored=stored == (address, password))
                device, _ = await client.async_read("/config/device")
                mqtt = device.get("mqtt") if type(device) is dict else None
                identity = mqtt.get("native_source_device_id") if type(mqtt) is dict else None
                identity = identity if type(identity) is str and re.fullmatch(r"e32_[0-9a-f]{12}", identity) else None
                value, status = await client.async_config_backup(self._request("validate", record))
                if status != 200:
                    raise ControllerLinkError("controller_response_invalid")
                summary = _summary(value)
        return RestoreCheck(record_id, address, password, value["fingerprint"], summary, identity)

    async def async_restore(self, check, *, record=None):
        """Apply exactly what the E32 checked, after a backup of the E32 as it is now (``record``: the uploaded
        file the check was made of, else the stored backup).

        Returns {"restart", "restart_scheduled", "online", "reenter"}: online is
        True once the restarted E32 answers again (None without a restart).
        """
        from asyncio import timeout
        if type(check) is not RestoreCheck:
            raise ControllerLinkError("controller_request_invalid")
        if record is None:
            record = self.record(check.record_id)
        elif record.get("id") != check.record_id:
            record = None
        if record is None:
            raise ControllerLinkError("setup_changed")
        stored = credentials(self.entry)
        async with self._lock:
            value = None
            async with self._client(check.address) as client:
                await self._sign_in(client, check.password, stored=stored == (check.address, check.password))
                before = await self._export(client)
                # The E32 as it is now becomes the undo point once the apply may have changed it, and
                # the backup being restored stays too: restoring the last undo point never loses it.
                try:
                    value, status = await client.async_config_backup(
                        self._request("apply", record, fingerprint=check.fingerprint))
                except BackupRejected as err:
                    if err.error == "save_partial":
                        await self._keep("pre_restore", before, keep=(record["id"],))
                    raise  # refused: the E32 is as it was, and so are the backups
                except ControllerLinkError as err:
                    if str(err) in _NOT_APPLIED:
                        raise
                    value = None  # sent, but no answer (a timeout, a reset connection)
                else:
                    if status != 201 or type(value) is not dict or value.get("applied") is not True:
                        value = None
            if value is None:
                # It may have been applied: both undo points stay, and the E32 checks the backup
                # again. No change left means the restore arrived (and this E32 is the one restored).
                await self._keep("pre_restore", before, keep=(record["id"],))
                arrived = await self._arrived(check, record)
                if arrived is not True:
                    raise ControllerLinkError("e32_restore_unconfirmed" if arrived is None else "e32_restore_not_applied")
                value = {"restart": check.summary["restart"], "restart_scheduled": check.summary["restart"],
                         "reenter": check.summary["reenter"]}
                names = check.summary.get("zigbee_devices")
            else:
                names = zigbee_names(value.get("zigbee_devices"))
                await self._keep("pre_restore", before)
            restart = value.get("restart") is True
            scheduled = value.get("restart_scheduled") is True
            reenter = [text for text in value.get("reenter") or [] if type(text) is str]
            self._adopt(check)
            online = None
            if scheduled:
                delay = value.get("restart_in_s")
                delay = delay if type(delay) is int and 0 <= delay <= 60 else RESTART_DELAY
                online = False
                try:
                    async with timeout(RESTART_WAIT):
                        await asyncio.sleep(delay + RESTART_POLL)
                        while not online:
                            try:
                                async with self._client(check.address) as client:
                                    await client.async_login(check.password)
                                    await client.async_read("/status/version")
                                online = True
                            except ControllerLinkError:
                                await asyncio.sleep(RESTART_POLL)
                except TimeoutError:
                    pass
        return {"restart": restart, "restart_scheduled": scheduled, "online": online, "reenter": reenter,
                **({"zigbee_devices": names} if names else {})}

    async def _arrived(self, check, record):
        """After an apply without a valid answer: does the E32 now hold the backup's settings?

        True: the E32's check finds nothing left to change. False: it finds
        changes (the apply did not arrive). None: no answer within RESTART_WAIT,
        or the password is refused (never tried twice).
        """
        from asyncio import timeout
        try:
            async with timeout(RESTART_WAIT):
                while True:
                    try:
                        async with self._client(check.address) as client:
                            await client.async_login(check.password)
                            value, status = await client.async_config_backup(self._request("validate", record))
                            if status == 200:
                                return not _summary(value)["changes"]
                    except ControllerLoginRejected:
                        return None
                    except ControllerLinkError:
                        pass  # restarting, or busy: ask again
                    await asyncio.sleep(RESTART_POLL)
        except TimeoutError:
            return None

    @callback
    def adopt(self, check):
        """The user confirmed: this installation uses the checked E32 from now on (it holds the settings)."""
        return self._adopt(check)

    def _adopt(self, check):
        """After a restore: this installation's E32 is the one restored (a replacement may differ).

        True when the entry uses check's E32 (now or already). Never an E32 of
        another installation in this Home Assistant (other_installation).
        """
        from .controller_setup_flow import CONTROLLER_ADDRESS, CONTROLLER_ID, CONTROLLER_PASSWORD
        from .product import commit_configuration, configuration_snapshot
        entry = self.entry
        if self.hass.config_entries.async_get_entry(entry.entry_id) is not entry:
            return False
        wanted = {CONTROLLER_ADDRESS: check.address, CONTROLLER_PASSWORD: check.password}
        if check.identity is not None:
            wanted[CONTROLLER_ID] = check.identity
        if all(entry.data.get(k) == v for k, v in wanted.items()):
            return True
        if other_installation(self.hass, entry, check):
            _LOGGER.warning("Hub settings restored; that Hub belongs to another installation and is not linked")
            return False
        from .e32_access import clear_rejected
        clear_rejected(self.hass, entry)
        if all(entry.data.get(k) == v for k, v in wanted.items() if k != CONTROLLER_PASSWORD):
            from .e32_access import save_password
            save_password(self.hass, entry, check.password)
            return True
        try:
            # Another address or another E32: the entry reloads and links it. An https address keeps the key confirmed for
            # it (in Hub connection, HA-LINK-1's L2), and never the previous address's key (with_pin).
            from .controller_security import with_pin
            commit_configuration(self.hass, entry, configuration_snapshot(entry),
                                 data=with_pin({**entry.data, **wanted}, check.address))
        except ValueError:
            _LOGGER.warning("Hub settings restored; the new Hub address could not be saved in Home Assistant")
            return False
        return True


# An uploaded backup file (the settings panel, 1.4.1): the E32 page's own export, at most this large on disk.
UPLOAD_MAX = 65536


def document_from_file(data):
    """The backup document of an uploaded file's bytes, or None when it is not an E32 settings backup (not UTF-8
    JSON, another format or board, or larger than a backup can be)."""
    if type(data) is not bytes or len(data) > UPLOAD_MAX:
        return None
    try:
        document = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    return document if valid_document(document) else None


def uploaded_record(document, passphrase=None):
    """A record of an uploaded backup file, for async_check and async_restore (never stored): its own id, so a check
    of one file is never applied with another, and the passphrase its owner gave (None: its passwords and keys are
    skipped)."""
    created = dt_util.parse_datetime(document["created"]) if type(document.get("created")) is str else None
    return {"id": "upload-" + secrets.token_hex(8), "kind": "upload",
            # The E32 writes "2026-11-01T03:00:00Z" when it knew the time (else null).
            "created": dt_util.as_utc(created).isoformat() if created is not None and created.tzinfo else None,
            "size": _size(document), "firmware": str(document.get("firmware") or "")[:64],
            "secrets": document.get("secrets") is not None, "document": document, "passphrase": passphrase}


def other_e32(entry, check):
    """True when check's E32 is not the entry's own one (another address, or another E32 identity)."""
    from .controller_setup_flow import CONTROLLER_ADDRESS, CONTROLLER_ID
    return (check.address != entry.data.get(CONTROLLER_ADDRESS)
            or entry.data.get(CONTROLLER_ID) not in (None, check.identity))


def entry_holding(hass, entry, identity, address):
    """True when another Emthera installation in this Home Assistant has this device: its id, or its address."""
    from .controller_link import controller_address
    from .controller_setup_flow import CONTROLLER_ADDRESS, CONTROLLER_ID
    for other in hass.config_entries.async_entries(DOMAIN):
        if other.entry_id == entry.entry_id:
            continue
        if identity is not None and other.data.get(CONTROLLER_ID) == identity:
            return True
        try:
            if controller_address(other.data.get(CONTROLLER_ADDRESS)) == address:
                return True
        except ControllerLinkError:
            pass  # no (valid) stored address
    return False


def other_installation(hass, entry, check):
    """True when check's E32 belongs to another OpenThermostat installation in this Home Assistant.

    The same E32 identity or address as another entry (entry_holding, also
    Hub connection's), or a restore that would move the E32's Home Assistant
    link away from another entry's adapter.
    """
    if entry_holding(hass, entry, check.identity, check.address):
        return True
    adapters = set()
    for other in hass.config_entries.async_entries(DOMAIN):
        if other.entry_id == entry.entry_id:
            continue
        adapter = other.options.get("adapter_id", other.data.get("adapter_id"))
        if type(adapter) is str and adapter:
            adapters.add(adapter)
    adapters.discard(entry.options.get("adapter_id", entry.data.get("adapter_id")))  # its own link
    return any(change["field"] == "mqtt.adapter_id" and change.get("from") in adapters
               for change in check.summary["changes"])


def backups(hass, entry):
    """The running backups of an entry, or None."""
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    return state.get(STATE_KEY) if state is not None else None


async def async_setup_backups(hass, entry, state):
    """Product entries with a stored E32 connection: load the backups and start the schedule."""
    if credentials(entry) is None:
        return None
    manager = E32Backups(hass, entry)
    await manager.async_load()
    state[STATE_KEY] = manager
    manager.start()
    entry.async_on_unload(manager.stop)
    return manager


async def async_remove_backups(hass, entry_id):
    """A removed installation leaves no backup files behind."""
    await Store(hass, STORE_VERSION, store_key(entry_id), private=True).async_remove()


# -- texts of the restore summary (EN/NL) ---------------------------------

_SECTIONS = {
    "network": ("Network", "Netwerk"),
    "bluetooth": ("Bluetooth sensors", "Bluetooth-sensoren"),
    "heating": ("Rooms", "Ruimtes"),
    "flow": ("Water temperature", "Watertemperatuur"),
    "boiler_display": ("Boiler type", "Keteltype"),
    "learned": ("What the Hub has learned", "Wat de Hub heeft geleerd"),
    "learned_boiler": ("What the Hub learned about the boiler", "Wat de Hub over de ketel leerde"),
    "zigbee": ("Zigbee devices", "Zigbee-apparaten"),
}
_FIELDS = {
    "hostname": ("Device name", "Apparaatnaam"),
    "interface_mode": ("Connection", "Verbinding"),
    "listenPort": ("Web page port", "Poort van de webpagina"),
    "emsEnabled": ("EMS", "EMS"),
    "emsForwarderEnabled": ("EMS forwarder", "EMS-doorsturing"),
    "rtcEnabled": ("Clock chip", "Klokchip"),
    "ntpEnabled": ("Time from the internet", "Tijd van internet"),
    "ntpHost": ("Time server", "Tijdserver"),
    "ntpUtcOffset": ("UTC offset", "Verschil met UTC"),
    "ntpDaylightUtcOffset": ("Daylight saving offset", "Verschil zomertijd"),
    "timeZone": ("Time zone", "Tijdzone"),
    "loggerEnabled": ("Debugging over socket", "Foutopsporing via socket"),
    "loggerHost": ("Debugging over socket", "Foutopsporing via socket"),
    "loggerPort": ("Debugging over socket", "Foutopsporing via socket"),
    "loggerTimeoutMs": ("Debugging over socket", "Foutopsporing via socket"),
    "mqtt.enabled": ("MQTT", "MQTT"),
    "mqtt.modern_shadow": ("Home Assistant link", "Koppeling met Home Assistant"),
    "mqtt.adapter_id": ("Code of the Home Assistant link", "Code van de Home Assistant-koppeling"),
    "mqtt.publishHomeAssistantDiscovery": ("MQTT discovery", "MQTT-discovery"),
    "mqtt.brokerAddress": ("MQTT broker", "MQTT-broker"),
    "mqtt.brokerPort": ("MQTT port", "MQTT-poort"),
    "mqtt.username": ("MQTT user", "MQTT-gebruiker"),
    "mqtt.password": ("MQTT password", "MQTT-wachtwoord"),
    "mqtt.clientId": ("MQTT client ID", "MQTT-client-ID"),
    "mqtt.base": ("MQTT topic", "MQTT-topic"),
    "mqtt.keepAlive": ("MQTT keep-alive", "MQTT-keep-alive"),
    "mqtt.interval": ("MQTT interval", "MQTT-interval"),
    "openweather.enabled": ("OpenWeather", "OpenWeather"),
    "openweather.latitude": ("OpenWeather", "OpenWeather"),
    "openweather.longitude": ("OpenWeather", "OpenWeather"),
    "openweather.interval": ("OpenWeather", "OpenWeather"),
    "openweather.appid": ("OpenWeather API key", "OpenWeather-API-sleutel"),
    "bt.scanTime": ("Bluetooth listening time", "Luistertijd Bluetooth"),
    "bt.scanInterval": ("Bluetooth pause", "Pauze Bluetooth"),
    "devices": ("Sensors", "Sensoren"),
    "rooms": ("Rooms", "Ruimtes"),
    "room_settings": ("Room settings", "Instellingen van de ruimtes"),
    "minimum_flow_c": ("Lowest water temperature", "Laagste watertemperatuur"),
    "minimum_flow_automatic": ("Lowest water temperature: automatic", "Laagste watertemperatuur: automatisch"),
    "maximum_flow_c": ("Highest water temperature", "Hoogste watertemperatuur"),
    "weather_curve": ("Weather compensation", "Weerafhankelijke regeling"),
    "apply_learned": ("Smart warm-up", "Slim opwarmen"),
    "curve_design_flow_c": ("Water temperature in hard frost (−10 °C)", "Watertemperatuur bij strenge vorst (−10 °C)"),
    "model": ("Boiler type", "Keteltype"),
    "tuning": ("Comfort and boiler care", "Comfort en zorg voor de ketel"),
    "tuning_manual": ("Comfort and boiler care: set by you", "Comfort en zorg voor de ketel: door jou ingesteld"),
    "learned": ("What the Hub has learned", "Wat de Hub heeft geleerd"),
    "learned_boiler": ("What the Hub learned about the boiler", "Wat de Hub over de ketel leerde"),
}
_REENTER = {
    "wifi_password": ("Wi-Fi password", "Wifi-wachtwoord"),
    "web_password": ("Web page password", "Wachtwoord van de webpagina"),
    "mqtt_password": ("MQTT password", "MQTT-wachtwoord"),
    "openweather_key": ("OpenWeather API key", "OpenWeather-API-sleutel"),
    "bluetooth_keys": ("Bluetooth sensor keys", "Sleutels van Bluetooth-sensoren"),
    "bluetooth_key": ("Bluetooth key for {v}", "Bluetooth-sleutel van {v}"),
    # A backup made on the other kind of device keeps the status light of this one.
    "status_light": ("Status light", "Statuslampje"),
    "learned_boiler": ("What the Hub learned about the boiler", "Wat de Hub over de ketel leerde"),
}
_WARNINGS = {
    "other_firmware": ("Made with software {v}.", "Gemaakt met software {v}."),
    "unknown_key": ("Skipped, not known by this software: {v}", "Overgeslagen, onbekend voor deze software: {v}"),
    "invalid_value": ("Invalid value: {v}", "Ongeldige waarde: {v}"),
    "learned_skipped": ("What the Hub learned could not be read from this backup; it keeps learning from what it has.",
                        "Wat de Hub geleerd heeft kon niet uit deze back-up worden gelezen; hij leert verder met wat hij al weet."),
    "interface_kept": ("The connection type stays as it is.", "Het verbindingstype blijft zoals het is."),
    "listen_port_kept": ("The web page port stays the same.", "De poort van de webpagina blijft gelijk."),
    "mqtt_off_until_password": ("MQTT stays off until you enter the MQTT password.",
                                "MQTT blijft uit tot je het MQTT-wachtwoord invoert."),
    "native_source_cleared": ("The room profile of this Hub is cleared because the Home Assistant link changes.",
                              "Het ruimteprofiel van deze Hub wordt gewist omdat de koppeling met Home Assistant verandert."),
    "weather_managed_kept": ("Weather settings are managed by Home Assistant and stay as they are.",
                             "De weerinstellingen worden door Home Assistant beheerd en blijven zoals ze zijn."),
    # E32 before rc.2: the rooms always came back in the trial run.
    "plan_mode_shadow": ("The rooms are restored in watching only.", "De ruimtes worden teruggezet in meekijken."),
    # rc.2: an active plan stays active; the takeover is confirmed on the E32 itself.
    "plan_takeover_confirm": ("The rooms keep control by the Hub from the backup. After the restore, every Hub has to confirm again "
                              "that it may control your boiler. Until you do that, it does not ask your boiler for heat.",
                              "De ruimtes houden de regeling door de Hub uit de back-up. Na het terugzetten moet elke Hub opnieuw "
                              "bevestigen dat hij je ketel mag regelen. Tot je dat doet, vraagt hij je ketel geen warmte."),
    # A backup made on the other board of the product (the gateway or the new board): the status light is not taken over.
    "from_other_board": ("This backup was made on a different device ({v}). The status light stays as this device has it.",
                         "Deze back-up is gemaakt op een ander apparaat ({v}). Het statuslampje blijft zoals dit apparaat het heeft."),
    # A device that may not control the boiler yet (the new board) puts an active plan back in the trial run.
    "plan_kept_shadow": ("This device does not control the boiler yet. So the rooms go back to watching only.",
                         "Dit apparaat regelt de ketel nog niet. De ruimtes gaan daarom terug naar meekijken."),
    "wifi_not_restored": ("Wi-Fi is not changed by a restore.", "Terugzetten verandert de wifi niet."),
    "secrets_skipped": ("Passwords and keys in the backup are skipped.",
                        "Wachtwoorden en sleutels in de back-up worden overgeslagen."),
    # rc.2: a backup made before it carries its secrets without the binding to its network settings.
    "secrets_unbound": ("This backup was made before 1.0 rc.2; make a new backup after the restore.",
                        "Deze back-up is van vóór 1.0 rc.2; maak na het terugzetten een nieuwe back-up."),
    "unknown_boiler_model": ("Unknown boiler type skipped: {v}", "Onbekend keteltype overgeslagen: {v}"),
    "unknown_language": ("Unknown language skipped.", "Onbekende taal overgeslagen."),
    # The boiler part of a Hub's backup (the Hub's own sentences, data/html/backup.js); a part that stays out says why.
    "learned_boiler_type": ("What the Hub learned about the boiler comes along. The Hub checks only the type of boiler, not the house: "
                            "if this backup comes from another house, choose “Learn again” under Learning afterwards.",
                            "Wat de Hub over de ketel leerde, komt mee. De Hub herkent alleen het type ketel, niet het huis: komt deze "
                            "back-up uit een ander huis, kies daarna “Opnieuw leren” onder Leren."),
    "learned_boiler_new": ("The Hub still has to get to know your boiler. You need not do anything.",
                           "De Hub moet je ketel nog leren kennen. Je hoeft niets te doen."),
    "learned_boiler_skipped": ("What the Hub learned about the boiler stays out: it could not be read from this backup.",
                               "Wat de Hub over de ketel leerde, blijft weg: het kon niet uit deze back-up gelezen worden."),
    "learned_boiler_skipped:other_boiler": ("What the Hub learned about the boiler stays out: this backup comes from another boiler.",
                                            "Wat de Hub over de ketel leerde, blijft weg: deze back-up komt van een andere ketel."),
    "learned_boiler_skipped:unknown_boiler": ("What the Hub learned about the boiler stays out: this backup does not say which boiler it comes from.",
                                              "Wat de Hub over de ketel leerde, blijft weg: deze back-up zegt niet van welke ketel het komt."),
    "learned_boiler_skipped:unreadable": ("What the Hub learned about the boiler stays out: it could not be read from this backup.",
                                          "Wat de Hub over de ketel leerde, blijft weg: het kon niet uit deze back-up gelezen worden."),
    "heating": ("Rooms: {v}", "Ruimtes: {v}"),
    "bluetooth": ("Bluetooth sensors: {v}", "Bluetooth-sensoren: {v}"),
}
# 1.4.14: the Zigbee part of a restore, in the sentences of the Hub's own page (data/html/backup.js): why it stays out ("zigbee:<reason>"; a
# reason this version does not know gets the general sentence), and the devices to pair again ("zigbee_pair_again:zb1", one line for all).
_ZIGBEE_SKIPPED = {
    "record_unreadable": ("The Zigbee devices stay out: the Hub cannot read its own list.",
                          "De Zigbee-apparaten blijven weg: de Hub kan zijn eigen lijst niet lezen."),
    "unknown_room": ("A Zigbee device comes back without a room, because that room is not there.",
                     "Een Zigbee-apparaat komt terug zonder ruimte, omdat die ruimte er niet is."),
    "other": ("The Zigbee devices in this backup cannot be used.", "De Zigbee-apparaten uit deze back-up zijn niet te gebruiken."),
}
_ZIGBEE_AGAIN = "zigbee_pair_again"
_ZIGBEE = {
    "again": ("Pair these Zigbee devices again after the restore: {v}. Then check their room.",
              "Koppel deze Zigbee-apparaten na het terugzetten opnieuw: {v}. Kijk daarna of hun ruimte klopt."),
    "device": ("Zigbee device {v}", "Zigbee-apparaat {v}"),
}
_WORDS = {
    "on": ("On", "Aan"), "off": ("Off", "Uit"), "hidden": ("will change", "verandert"),
    "changes": ("These settings change:", "Deze instellingen veranderen:"),
    "notes": ("Notes, and what is skipped:", "Opmerkingen, en wat wordt overgeslagen:"),
    "explanation": ("Explanation", "Uitleg"),
    "reenter": ("Enter these again on the Hub page afterwards:", "Voer dit daarna opnieuw in op de Hub-pagina:"),
    "restart": ("The Hub restarts after the restore; Home Assistant waits until it answers again.",
                "De Hub start na het terugzetten opnieuw op; Home Assistant wacht tot hij weer antwoordt."),
    "daily": ("daily", "dagelijks"), "manual": ("manual", "handmatig"),
    "pre_restore": ("before a restore", "vóór terugzetten"),
    "secrets": ("with passwords and keys", "met wachtwoorden en sleutels"),
}


def _language(language):
    return {"nl": 1}.get(str(language or "en").split("-")[0], 0)


def _text(table, key, language, detail=""):
    texts = table.get(key)
    return texts[_language(language)].replace("{v}", detail) if texts else key + (f": {detail}" if detail else "")


def _coded(table, item, language):
    if str(item) in table:  # a note whose sentence depends on its reason ("learned_boiler_skipped:other_boiler")
        return _text(table, str(item), language)
    code, _, detail = str(item).partition(":")
    if table is _WARNINGS and code == "zigbee":
        return _text(_ZIGBEE_SKIPPED, detail if detail in _ZIGBEE_SKIPPED else "other", language)
    return _text(table, code, language, detail) if code in table else str(item)


def _zigbee_name(name, language, devices=None):
    """The device by the name every screen has, when the Hub told what it is; else by the number of its key."""
    device = (devices or {}).get(name)
    if device is not None:
        from .zigbee_devices import shown_name
        return shown_name(name, device["kind"], ("en", "nl")[_language(language)], device)
    number = "".join(c for c in str(name) if c.isdigit())
    return _text(_ZIGBEE, "device", language, number) if number else str(name)


def _again_lines(items, language, devices=None):
    """(what to enter again, one line each; the one line of the Zigbee devices to pair again, or None)."""
    zigbee = [str(item).partition(":")[2] for item in items if str(item).partition(":")[0] == _ZIGBEE_AGAIN]
    rest = [f"- {_coded(_REENTER, item, language)}" for item in items if str(item).partition(":")[0] != _ZIGBEE_AGAIN]
    return rest, _text(_ZIGBEE, "again", language, ", ".join(_zigbee_name(name, language, devices) for name in zigbee)) if zigbee else None


def _shown(value, language, field=None, devices=None):
    if field == "model":  # the boiler type (G8: "none" is empty): its name when the list is here, else the id as it is
        from .boiler_choice import models_if_loaded
        known = models_if_loaded().get(value) if type(value) is str else None
        return known["name"] if type(known) is dict and type(known.get("name")) is str else _shown(None if value == "none" else value, language)
    if value is True:
        return _text(_WORDS, "on", language)
    if value is False:
        return _text(_WORDS, "off", language)
    if isinstance(value, list):
        return ", ".join(_zigbee_name(v, language, devices) if field == "zigbee" else str(v) for v in value) if value else "—"
    if value is None or value == "":
        return "—"
    return str(value)


def _tuning_lines(change, label, language, std=False):
    """Comfort and boiler care: one line per changed setting, by its plain name and with its value
    in words as the E32's Home page shows it (tuning), or who set it (tuning_manual)."""
    from .learned_overview import KNOB, LEAD_KNOBS, TEXT, knob_value
    lang = ("en", "nl")[_language(language)]
    words = TEXT[lang]
    care = _text(_FIELDS, "tuning", language)
    was, now = change.get("from"), change.get("to")
    if change["field"] == "tuning":
        was, now = (value if isinstance(value, dict) else {} for value in (was, now))

        def shown(key, value):
            return knob_value(key, value, lang) if type(value) in (int, float) else "—"
        changed = [key for key in KNOB if was.get(key) != now.get(key)]
        lines = [f"- {care} · {words['knob.' + key]}: {shown(key, was.get(key))} → {shown(key, now.get(key))}"
                 for key in changed]
    else:
        was, now = (set(value) if isinstance(value, list) else set() for value in (was, now))

        def who(key, mine):
            learns = KNOB[key][0] and not (std and key in LEAD_KNOBS)
            return words["yours" if mine else "automatic" if learns else "standard"].strip("()")
        lines = [f"- {care} · {words['knob.' + key]}: {who(key, key in was)} → {who(key, key in now)}"
                 for key in KNOB if (key in was) != (key in now)]
    return lines or [f"- {label}: {_text(_WORDS, 'hidden', language)}"]


# The explanation behind one tap that goes with a note (the Hub's own, data/html/backup.js).
_NOTE_WHY = {
    "learned_boiler_new": ("The first time it heats, your boiler may switch on and off more often. When the Hub sees which water "
                           "temperature keeps your boiler burning steadily, it asks for that. That takes at least half an hour of heating.",
                           "Bij het eerste stoken kan je ketel vaker aan- en uitgaan. Zodra de Hub ziet bij welke watertemperatuur je "
                           "ketel rustig blijft branden, vraagt hij die. Dat is op zijn vroegst na een half uur stoken."),
}


def note_why(summary, language):
    """The explanation of the notes of a check, or "" (the panel puts it behind its own tap)."""
    return " ".join(_text(_NOTE_WHY, item, language) for item in summary["warnings"] if item in _NOTE_WHY)


def summary_text(summary, language, std=False, fold=True):
    """The E32's check as a short list in the user's language (no secret: those are only named). std: the Hub keeps
    the warm-up times of a new room as a standard value (1.4.14)."""
    lines = []
    names = summary.get("zigbee_devices") or {}
    if summary["changes"]:
        lines.append(_text(_WORDS, "changes", language))
        for change in summary["changes"]:
            if (change["section"], change["field"]) == ("shelly", "manifolds_removed") and type(change.get("from")) is list:
                # 1.4.13 (ronde 8, X6): each circuit the restore removes, in the Hub's sentence
                from .manifold_form import removed_lines
                lines += ["- " + line for line in removed_lines(change["from"], ("en", "nl")[_language(language)])]
                continue
            section = _text(_SECTIONS, change["section"], language)
            name = _text(_FIELDS, change["field"], language)
            label = section if name == section or change["section"] == "zigbee" else f"{section} · {name}"
            if change["field"] in ("tuning", "tuning_manual") and not change.get("hidden"):
                lines += _tuning_lines(change, label, language, std)
                continue
            kind = "zigbee" if change["section"] == "zigbee" else "model" if (change["section"], change["field"]) == ("boiler_display", "model") else None
            value = (_text(_WORDS, "hidden", language) if change.get("hidden")
                     else f"{_shown(change.get('from'), language, kind, names.get('from'))} → "
                          f"{_shown(change.get('to'), language, kind, names.get('to'))}")
            lines.append(f"- {label}: {value}")
    if summary["warnings"]:
        lines += ["", _text(_WORDS, "notes", language)]
        for item in summary["warnings"]:
            lines.append(f"- {_coded(_WARNINGS, item, language)}")
            if fold and item in _NOTE_WHY:  # the form's text is markdown: one tap opens the explanation
                lines += ["", f"  <details><summary>{_text(_WORDS, 'explanation', language)}</summary>",
                          "", f"  {_text(_NOTE_WHY, item, language)}", "", "  </details>"]
    rest, again = _again_lines(summary["reenter"], language, names.get("to"))
    if rest:
        lines += ["", _text(_WORDS, "reenter", language), *rest]
    if again:
        lines += ["", again]
    if summary["restart"]:
        lines += ["", _text(_WORDS, "restart", language)]
    return "\n".join(lines).strip()


def reenter_text(items, language, names=None):
    rest, again = _again_lines(items, language, (names or {}).get("to"))
    return "\n".join([*rest, *([f"- {again}"] if again else [])]) or "-"


async def async_created_text(hass, record):
    """When a stored backup was made, as a person reads a date: in Home Assistant's language and time zone ("1 December
    2026, 22:15"), by the helper of the Hub connection's move (async_date_words)."""
    from .controller_setup_flow import async_date_words
    return await async_date_words(hass, _created(record))


async def async_record_label(hass, record, language):
    """One stored backup as the restore form lists it: when, which kind and its size."""
    parts = [await async_created_text(hass, record), _text(_WORDS, record["kind"], language),
             f"{max(1, round(record['size'] / 1024))} kB"]
    if record.get("secrets"):
        parts.append(_text(_WORDS, "secrets", language))
    return " · ".join(parts)


def last_backup(manager):
    """For the sensor: the time of the last good backup, the number kept and the newest size."""
    records = manager.records()
    return manager.last_success, {"count": len(records), "size": records[0]["size"] if records else None}
