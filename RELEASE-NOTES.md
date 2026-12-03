# HA 1.4.9 — a list of your boiler's messages, a heating-curve card that matches the device, quiet messages after a restart, and linking to a Hub
<!-- user-release-notes:v2:en -->

This version adds a list of the last boiler messages, reads boiler codes better, repairs the heating-curve card, stops
repeating messages after a restart and links to an Emthera Hub without a detour. It works with firmware 1.4.6 on the
BBQKees Gateway E32 V2 and with the first firmware of the Emthera Hub (1.4.9-rc.1). No firmware is part of this
release. Needs Home Assistant 2026.10.0 or newer.

## New

- **Recent boiler messages.** A card on the Boiler tab with the last 50 faults, lockouts, maintenance messages and
  service modes: what each means, what to do, when it started and how long it was seen. Repeated ignition tries show as
  one message. Each message is also in the Logbook.
- **Unknown codes have their own block** under the messages: how often each was seen and for how long. Often such a
  code is normal; if it stays long or the house stays cold, look it up in your boiler's manual.
- **Boilers that give no service number** (a boiler behind an adapter). A code that is a fault in every case the lists
  know now reads as a fault, and one that is always normal running as normal running, instead of "Unknown code". **For
  such a boiler you can now get a fault message on your phone where none came before.**
- **Linking to another Hub.** Connecting asks one question and says what happens to your rooms: rooms the Hub also has
  stay as they are, a room it does not have disappears from Home Assistant. If the Hub replaces an older device,
  switch the older one off first.
- **The Hub is called "Emthera Hub"** on its device line instead of "E32 V2", after the next start.
- **A Smart floor manifold of the Hub** shows under its name, with its rooms, highest temperature and state. You change
  it on the Hub; a manifold whose parts are not mounted yet is not offered.
- **Heating-curve card.** The line is drawn for the room temperature the device counts with, so the "Now" point lies on
  it. The card shows the water temperature the Hub really asks of the boiler, and "would ask" while it only watches.
- **Texts about learning.** A room that is still learning says "It learns each time this room warms up." A morning
  counts as on time from 20 minutes early up to and including 10 minutes late.
- **The update list is checked against the maker's two public keys.** Version 1.4.8 held none and could verify no list.
- **The Emthera mark** shows in the Marketplace and the sidebar.
- **A notice that Home Assistant lost comes back.** Home Assistant forgets its notifications at a restart; one whose
  cause is still present is put back, without a new message to a phone.

## Fixed

- **A restart is no longer news.** After a restart, a reload, the move or an update, a message that was already sent
  and is still true is not sent again. A short loss of the connection no longer keeps a message back, nor does one
  message that cannot be sent hold back the others.
- **Another fault code is its own message**; each code is sent at most once in two hours, and one ignition try does
  not end a fault.
- **A device that is heard but sends no values** now gets a message; the Heating problem sensor says the same.
- **The heating-curve line was too high in some houses** (a room that only heats along, or Smart warm-up running). A
  reading just under zero no longer shows as "−0".
- **The move to Emthera.** A move that fails after its window was closed always leaves a notice, a blocked move says
  what is in the way, and the undo puts back every HomeKit number the move carried. The undo also works in a house that
  kept a Repair of the old name; before, it stopped and said nothing was changed.

## Updating

- Update Emthera in the Marketplace and restart Home Assistant. If the cards look as before, reload the page once.
- **The Firmware entity.** While `updates.emthera.nl` has no update list yet, it says "The update list could not be
  reached." (or "...could not be refreshed since <date>." if it read one before) and keeps your installed version as
  the latest. This is no fault: no Repair, nothing becomes Unavailable.
- Automations that read the display-code sensor's attributes: for a code without a service number `severity`,
  `severity_text`, `meaning`, `advice` and `code_table` can now have a value where they said unknown. Nothing was
  renamed or removed.

## Limitations

- No firmware comes with this release, and the Hub's firmware is a release candidate. An update of a Hub through the
  update list is not proven yet: the website's certificate chain, and Home Assistant offering and installing it.
- Not tried on a real boiler with a fault (recorded and made-up data, a trial Home Assistant with a pretended device),
  nor on a real floor manifold.
- At the first start after this update only, with a boiler fault message open: a different fault code is not reported
  as new, and without a phone the notice stays away until that fault has ended.
- A code that is normal running for some EMS boiler stays "Unknown code" without a service number, also where it is a
  fault for yours. Low water pressure is still reported from the pressure reading.
- The messages card counts only time in which the boiler was watched; after a crash or a power cut that time can be up
  to ten minutes short.
- The heating-curve card was not tried with several heating circuits; for up to five minutes after the outdoor
  temperature jumps, the "Now" point can lie off the line.
- Carrying the HomeKit numbers in the move was confirmed on one real installation with Apple Home; a started HomeKit
  bridge was not part of our own tests.

# HA 1.4.8 — the move to Emthera, made sturdy
<!-- user-release-notes:v2:en -->

This version repairs the move from OpenThermostat to Emthera. **Installed 1.4.7 and the move did not complete?
Nothing of yours was changed. Update Emthera to 1.4.8 in the Marketplace and restart Home Assistant; the move then
runs.** It works with firmware 1.4.6 on the BBQKees Gateway E32 V2; the firmware is not part of this release. Needs
Home Assistant 2026.10.0 or newer.

## New

- Nothing new: this version only repairs the move.

## Fixed

- The move stopped with "The move did not complete" on a Home Assistant that has a device of another integration
  with a three-part identifier, for example the HomeKit bridge. Nothing was changed or lost when that happened.
- Apple Home keeps your thermostats: the move now carries the HomeKit bridge's accessory numbers to the new name.
  Before, Apple Home would have shown them as new accessories after the move. If a bridge cannot be carried, the
  move goes on and its message says so.
- The move is sturdier at its edges: it waits until the previous version has written its files, copies again when a
  file changed meanwhile, leaves damaged files of Home Assistant alone, puts everything back when it fails, and
  finishes or undoes by itself at the next start after a power cut.
- When the previous version does not stop cleanly, the move does not start and says in one sentence what to do.
- Rooms, valves, room groups and the diagnostics no longer trip over a device with such an identifier either.

## Updating

- Installed 1.4.7 and the move did not complete: update Emthera in the Marketplace and restart Home Assistant. The
  move then runs by itself within a few minutes, or press Submit again under Settings → Devices & services → Add
  integration → Emthera. It takes about half a minute.
- Not moved yet: the steps are in the manual, section 9.4:
  https://github.com/dielessen/emthera-ha/blob/main/docs/INSTALL.md#94-update-from-the-release-before-the-rename-146-and-older
- Needs Home Assistant 2026.10.0 or newer, with the MQTT integration. Tested on Home Assistant 2026.10.0, 2026.10.4
  and 2026.11.1.

## Limitations

- Works with a BBQKees Gateway E32 V2 on firmware 1.4.6, or an Emthera Hub.
- The Hub support does nothing until a Hub is connected.
- Carrying the HomeKit accessory numbers was tested against a copy of Home Assistant's own rules, not yet against a
  real HomeKit bridge.
- On Home Assistant 2026.10 with HACS only the way by hand of section 9.4 has been tried.
- The firmware update entity offers nothing today.

# HA 1.4.7 — the integration is now called Emthera, in its own repository
<!-- user-release-notes:v2:en -->

The integration has a new name, **Emthera**, and a new repository:
https://github.com/dielessen/emthera-ha. It works with firmware 1.4.6 on the
BBQKees Gateway E32 V2; the firmware itself is not part of this release and
stays 1.4.6. Needs Home Assistant 2026.10.0 or newer.

**Coming from OpenThermostat 1.4.6 or older? Do not use "Update" on the old
OpenThermostat entry and do not delete the integration under Settings →
Devices & services.** Your installation, entities, history and automations
move by themselves, and the move can be undone. The steps are under
Updating.

## New

- The pages and texts say "Hub" where they said "E32" (the device is the
  same). Entity IDs stay.
- The firmware update entity reads the signed update list of emthera.nl. Today
  that list is not published, so the entity says in one sentence that the
  update list could not be verified and offers nothing.
- The integration also contains support for the Emthera Hub, which is in
  development and not for sale yet (see https://emthera.nl). It does nothing
  until a Hub is connected.

## Fixed

- Home Assistant 2026.11 no longer logs "deprecated" warnings about the
  thermostats (they stop working in Home Assistant 2027.11).
- An entity you disabled no longer breaks the update of other entities
  ("setting up the metrics failed"), and a disabled update entity no longer
  reads the device or asks for the update list.
- Home Assistant no longer warns about a "blocking call" when the integration
  starts: its own files are read outside Home Assistant's event loop.
- The notice about a new version of the integration also appears when the
  update comes from the new repository.

## Updating

You do not update, you move. The steps are in the manual, section 9.4:
https://github.com/dielessen/emthera-ha/blob/main/docs/INSTALL.md#94-update-from-the-release-before-the-rename-146-and-older

- Add the new repository to the Marketplace by link, install Emthera and
  restart Home Assistant; the old actions (`open_thermostat.…`) keep working
  throughout the 1.x releases.
- Needs Home Assistant 2026.10.0 or newer, with the MQTT integration. Tested
  on Home Assistant 2026.10.0, 2026.10.4 and 2026.11.1.

## Limitations

- Works with a BBQKees Gateway E32 V2 on firmware 1.4.6, or an Emthera Hub.
- The Hub support does nothing until a Hub is connected.
- On Home Assistant 2026.10 with HACS only the way by hand of section 9.4 has
  been tried.
- The firmware update entity offers nothing today (see New).

Earlier versions were released as OpenThermostat: see the [releases of the old repository](https://github.com/dielessen/openthermostat-ha/releases).
