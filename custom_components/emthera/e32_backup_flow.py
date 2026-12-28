"""Configure -> Advanced -> Restore settings to this E32: one stored backup back onto an E32.

Choose a backup by date (and, for a replacement E32, its address and
password), let the E32 check it and read what changes, what is skipped and
what must be entered again, then tick the confirmation: only then Home
Assistant backs up the E32 as it is and restores the chosen file. The rooms
keep the mode of the backup; a new or reset E32 controls the boiler only after
its owner confirms the takeover on the E32 page. A restore that changes the network or Bluetooth restarts the E32;
Home Assistant waits until it answers again. When the E32's answer to the
restore is lost, the E32 checks the backup again: nothing left to change means
it arrived.

A replacement E32 that already holds the backup's settings (restored on its own
page, or an earlier restore whose answer was lost) has nothing to restore: the
form then offers to use that E32 from now on, after a tick of its own.
"""
from __future__ import annotations

import asyncio

import probatio as vol
from homeassistant.core import callback
from homeassistant.helpers import selector

from .e32_care import standard_leads_of
from .controller_link import BackupRejected, ControllerLinkError, controller_address
from .e32_backup import (RestoreCheck, async_created_text, async_record_label, backups, credentials, other_e32,
                         other_installation, reenter_text, summary_text)

# The E32's refusals (ConfigBackupRoute.cpp) as this form's errors.
REFUSALS = {
    "boiler_owned": "e32_restore_boiler_owned",
    "busy": "e32_restore_busy",
    "settings_changed": "e32_restore_settings_changed",
    "wrong_passphrase": "e32_restore_wrong_passphrase",
    "invalid_passphrase": "e32_restore_wrong_passphrase",
    "newer_schema": "e32_restore_newer_backup",
    "save_failed_restored": "e32_restore_save_failed",
    "save_partial": "e32_restore_save_partial",
    "out_of_memory": "e32_restore_busy",
}
# The sign-in and connection codes this form names itself (controller_connection's texts).
CONNECTION_ERRORS = frozenset({
    "controller_address_invalid", "controller_password_required", "controller_auth_failed",
    "controller_unreachable", "controller_update_required", "controller_session_capacity",
    "controller_try_again_later", "controller_response_invalid", "controller_no_own_password",
    # e32_backup.async_restore: no valid answer to the apply, and the E32's check again
    "e32_restore_unconfirmed", "e32_restore_not_applied",
})


def restore_error(err):
    if isinstance(err, BackupRejected):
        return REFUSALS.get(err.error, "e32_restore_invalid" if err.status in (400, 413) else "e32_restore_failed")
    code = str(err) if isinstance(err, ControllerLinkError) else ""
    return code if code in CONNECTION_ERRORS else "e32_restore_failed"


def restore_login(entry, address, password):
    """(address, password) of the E32 to check a backup on, as the form takes them (also the settings panel, 1.4.1):
    the address normalised; no password means the stored one, which is never sent to another address. Raises
    ControllerLinkError (controller_address_invalid, controller_password_required)."""
    from .controller_setup_flow import CONTROLLER_ADDRESS
    address = controller_address(address)
    if type(password) is not str:
        raise ControllerLinkError("controller_password_required")
    if not password:
        # Never send the stored password to another address.
        if address != entry.data.get(CONTROLLER_ADDRESS):
            raise ControllerLinkError("controller_password_required")
        password = credentials(entry)[1]
    if not 1 <= len(password) <= 128:
        raise ControllerLinkError("controller_password_required")
    return address, password


def check_outcome(hass, entry, check):
    """What follows the E32's check of a backup (the confirm step, and the settings panel): an error key
    (e32_restore_other_e32, e32_restore_other_installation), "adopt" (another E32 that holds the settings already),
    "nothing" (this E32 holds them) or "confirm" (settings change)."""
    from .controller_setup_flow import CONTROLLER_ID
    from .native_provisioning import SOURCE_OPTION
    if (check.identity is not None and entry.data.get(CONTROLLER_ID) not in (None, check.identity)
            and SOURCE_OPTION in entry.options):
        # Another E32 cannot take over the older Home Assistant room profile of this installation.
        return "e32_restore_other_e32"
    if other_installation(hass, entry, check):
        # Never restore onto (or take over) the E32 of another installation in this Home Assistant.
        return "e32_restore_other_installation"
    if not check.summary["changes"]:
        # It holds the backup's settings already; another E32 than this installation uses is offered to adopt.
        return "adopt" if other_e32(entry, check) else "nothing"
    return "confirm"


def done_reason(result):
    """The closing sentence's key of a finished restore (async_restore's answer)."""
    return ("e32_restore_done_online" if result["online"] is True
            else "e32_restore_done_waiting" if result["restart_scheduled"]
            else "e32_restore_done_restart" if result["restart"] else "e32_restore_done")


class E32RestoreSteps:
    """The options-flow steps of a restore (mixed into ProductOptionsFlow)."""

    def _restore_language(self):
        return self.hass.config.language

    async def async_step_e32_restore(self, user_input=None):
        from .controller_setup_flow import CONTROLLER_ADDRESS
        entry = self.config_entry
        manager = backups(self.hass, entry)
        if manager is None:
            return self.async_abort(reason="e32_restore_unavailable")
        records = manager.records()
        if not records:
            return self.async_abort(reason="e32_restore_no_backups")
        errors = {}
        if (error := getattr(self, "_restore_error", None)) is not None:
            errors["base"] = error
            self._restore_error = None
        if user_input is not None:
            try:
                record = manager.record(user_input.get("backup"))
                if record is None:
                    raise ControllerLinkError("e32_restore_failed")
                typed = user_input.get("password") or ""
                carried = getattr(self, "_restore_carried", None)
                if not typed and carried is not None and controller_address(user_input.get("address", "")) == carried[0]:
                    # HA-LINK-1 (L2): the password typed in Hub connection for this very address (never shown, never
                    # used for another address).
                    typed = carried[1]
                address, password = restore_login(entry, user_input.get("address", ""), typed)
            except ControllerLinkError as err:
                errors["base"] = restore_error(err)
            else:
                self._restore_choice = (record["id"], address)
                self._restore_task = self.hass.async_create_task(
                    manager.async_check(address, password, record["id"]), "Emthera check Hub backup")
                return self._restore_wait("e32_restore_checking", "e32_restore_check")
        language = self._restore_language()
        chosen, address = getattr(self, "_restore_choice", (records[0]["id"], entry.data.get(CONTROLLER_ADDRESS, "")))
        if manager.record(chosen) is None:
            chosen = records[0]["id"]
        schema = vol.Schema({
            vol.Required("backup", default=chosen): selector.SelectSelector({"options": [
                {"value": r["id"], "label": await async_record_label(self.hass, r, language)} for r in records]}),
            vol.Required("address", default=address): str,
            # No stored password is ever sent back to a browser.
            vol.Optional("password"): selector.TextSelector({"type": "password"}),
        })
        return self.async_show_form(step_id="e32_restore", data_schema=schema, errors=errors,
                                    description_placeholders={"count": str(len(records))})

    def _restore_wait(self, step_id, action):
        # Always shown first, also for a task that already finished: the form's
        # input must never be handed on to the step after the progress.
        return self.async_show_progress(step_id=step_id, progress_action=action, progress_task=self._restore_task)

    async def _restore_progress(self, step_id, action, done_step):
        task = self._restore_task
        if task is None:
            return self.async_abort(reason="e32_restore_cancelled")
        if not task.done():
            return self._restore_wait(step_id, action)
        self._restore_task = None
        try:
            self._restore_result = task.result()
        except asyncio.CancelledError:
            return self.async_abort(reason="e32_restore_cancelled")
        except Exception as err:  # noqa: BLE001 - every failure becomes a named form error
            self._restore_error = restore_error(err)
            return self.async_show_progress_done(next_step_id="e32_restore")
        return self.async_show_progress_done(next_step_id=done_step)

    async def async_step_e32_restore_checking(self, user_input=None):
        return await self._restore_progress("e32_restore_checking", "e32_restore_check", "e32_restore_confirm")

    async def async_step_e32_restore_confirm(self, user_input=None):
        entry = self.config_entry
        manager = backups(self.hass, entry)
        check = getattr(self, "_restore_result", None)
        record = (manager.record(check.record_id) if manager is not None and isinstance(check, RestoreCheck)
                  else None)
        if record is None:
            return self.async_abort(reason="e32_restore_unavailable")
        outcome = check_outcome(self.hass, entry, check)
        if outcome in ("e32_restore_other_e32", "e32_restore_other_installation"):
            self._restore_error = outcome
            return await self.async_step_e32_restore()
        if outcome == "adopt":
            return await self.async_step_e32_restore_adopt()
        if outcome == "nothing":
            return self.async_abort(reason="e32_restore_nothing")
        errors = {}
        if user_input is not None:
            if user_input.get("confirm") is not True:
                errors["base"] = "e32_restore_confirm_required"
            else:
                self._restore_check = check
                self._restore_task = self.hass.async_create_task(
                    manager.async_restore(check), "Emthera restore Hub backup")
                return self._restore_wait("e32_restore_applying", "e32_restore_apply")
        return self.async_show_form(step_id="e32_restore_confirm", errors=errors, data_schema=vol.Schema({
            vol.Required("confirm", default=False): selector.BooleanSelector()}),
            description_placeholders={"created": await async_created_text(self.hass, record),
                                      "summary": summary_text(check.summary, self._restore_language(),
                                                              bool(standard_leads_of(self.hass, entry)))})

    async def async_step_e32_restore_adopt(self, user_input=None):
        entry = self.config_entry
        manager = backups(self.hass, entry)
        check = getattr(self, "_restore_result", None)
        record = (manager.record(check.record_id) if manager is not None and isinstance(check, RestoreCheck)
                  else None)
        if record is None:
            return self.async_abort(reason="e32_restore_unavailable")
        errors = {}
        if user_input is not None:
            if user_input.get("confirm") is not True:
                errors["base"] = "e32_restore_adopt_confirm_required"
            elif manager.adopt(check):
                return self.async_abort(reason="e32_restore_adopted")
            else:
                errors["base"] = "e32_restore_adopt_failed"
        return self.async_show_form(step_id="e32_restore_adopt", errors=errors, data_schema=vol.Schema({
            vol.Required("confirm", default=False): selector.BooleanSelector()}),
            description_placeholders={"address": check.address, "created": await async_created_text(self.hass, record)})

    async def async_step_e32_restore_applying(self, user_input=None):
        return await self._restore_progress("e32_restore_applying", "e32_restore_apply", "e32_restore_done")

    async def async_step_e32_restore_done(self, user_input=None):
        result = self._restore_result
        return self.async_abort(reason=done_reason(result), description_placeholders={
            "reenter": reenter_text(result["reenter"], self._restore_language(), result.get("zigbee_devices"))})

    @callback
    def async_remove(self):
        task = getattr(self, "_restore_task", None)
        # Home Assistant has already cancelled the flow's progress task before it calls this (data_entry_flow
        # _async_remove_flow_progress: async_cancel_progress_task, then async_remove): closing the window stops a running
        # check AND a running restore (both are the progress task). What the Hub already received it applies as one or
        # not at all; a later check of the same backup says which. The line below stops a check only (then already
        # stopped, a no-op); it never stops a restore by itself.
        if task is not None and not task.done() and getattr(self, "_restore_check", None) is None:
            task.cancel()
        self._restore_task = None
        super().async_remove()
