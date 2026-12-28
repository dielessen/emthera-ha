# HA 1.4.14
<!-- user-release-notes:v2:en -->

This goes with Hub 1.4.14. It was only tested on a simulated Hub, not on a real system.

Needs Home Assistant 2026.10.0 or newer.

## New

- Set a manifold's highest water, if the Hub offers it.
- With floor heating and highest water above 60 °C, Emthera asks to set 60 °C.
- Raised that water, with radiators and Smart warm-up? "Learn again" is advised.
- A room not warm enough is shown, with advice.
- A week program time can set a room's state.
- With most OpenTherm boilers chosen on the Hub, "Status and faults" lists fault codes.
- If the Hub stops controlling your boiler, boiler fault recipients get a phone message.
- So does a device on the Hub's address for 30 minutes, even on Hub 1.4.13.
- "Control again" shows when it can help.
- Choose your own supply and return sensors in Settings, Heating and boiler.
- The heating ignores them.
- Zigbee valves and thermometers paired on the Hub show in Emthera.
- A Zigbee thermometer can be a room's source. See "State" and "Last heard".
- A Zigbee valve uses its own sensor, so the room can get warmer or colder than you chose.
- After a restore, Emthera names Zigbee devices to pair again.
- During a radio chip update, the Hub refuses a Bluetooth search and says why.
- Emthera says when a new version is too large for the Hub.
- "Radio chip software" can offer an update. You only need it for Zigbee.

## Changed

- A sensor "Reason" now has `warm_up_watching` ("Would warm up") and `away_return_watching` ("Back soon").
- They replace `warm_up` and `away_return` while the Hub does not control the boiler.
- `hot_water` and `boiler_pause` are then hidden, also with a lost reading or silent OpenTherm boiler.
- "Smart warm-up start" then has no time, see `would_start`.
- `start_now` is then false, see `would_start_now`.
- `warming_up_for` is then empty, see `would_warm_up_for`.
- While the Hub watches or has stopped, no screen says it heats.
- Waiting for a new confirmation below 8 °C, the Hub runs the boiler low. Screens say so.
- Without boiler contact, a room that wants heat says "Wants heat".
- An automation on `hvac_action` then sees "idle".
- A silent EMS boiler shows no "Heating" or burner, and "Boiler activity" is Unknown.
- A room off by week program shows "Auto", not "Off".
- Choosing `auto` then does not switch it on, `turn_on` does.
- "Comfort style" is gone. It did nothing to the heating.
- Automations using it stop working.
- In Settings, a holiday without end date gets one a week ahead.
- When linking the Hub, MQTT fields are under "More".
- Before boiler wire work, screens ask to unplug the boiler.
- Attributes have names, most codes read as words. Automation values are the same.
- The boiler fault message is on by default.
- A room sensor without unit counts as °C. After ten minutes a repair asks you to fix it.
- With Zigbee, a radio chip still for ten minutes gives "The radio chip is not running".
- "Radio chip software" then says "Not running", or "Unknown" if unsure it is current.
- A supply or return sensor without unit does not count.
- No night advice when the week program had a room off.
- As in 1.4.13, the forecast plan does not steer the heating.
- OpenTherm shows more gas, as the burner's lowest setting now counts. The boiler uses no more.
- OpenTherm gas can say "rough estimate". No night saving or gas per room.
- A quiet Zigbee2MQTT or ESPHome thermometer counts ten hours, not three.
  Its device must report humidity, pressure, battery or voltage. After three hours of asking heat,
  or with a second working thermometer, three hours stays.
- If a quiet thermometer reads too low, a floor without its own limit can get too warm.
- If it sticks at 01:00, we calculated about 2 °C above target, 5 at worst. Before, at most about 1 °C.

## New names

Entity IDs and history stay.

- "Floor circuit" is now "Manifold". "Radiator circuit" is now "Radiator group".
- A room's "Heating" choice is now "State". "Heats along" is now "Heat along only".
- "Water temperature by weather compensation" is now "Water temperature for the weather".
- "Gas for heating yesterday (boiler's estimate)" is now "Heating gas yesterday (estimate)".
- "Outdoor temperature" is now "Outside temperature".
- "Warm on time yesterday (minutes late)" is now "Late warm-up yesterday".
- "Hot water enabled" is now "Hot water on the boiler".
- "Bluetooth sensors on the Hub" is now "Sensors on the Hub".

## Fixed

- Emthera no longer logs an error every ten minutes, or start-up warnings.
- The MQTT user name stays after a refused login.
- An idle boiler in fault counts no burner time or gas.
- Daily gas no longer jumps back after a restart.
- "Who controls the boiler" no longer wrongly names the Hub.
- Large houses can save all plans, valves and Shelly devices.
- On-time dots no longer skip a repeated result. "Next time earlier" is gone.
- OpenTherm: boiler power from your gas meter could be twice too high.
  Took that number in 1.4.13? Compare it with the type plate.

## Updating

- Update the Hub to 1.4.14, then Emthera in the Marketplace. Restart. Reload if cards look old.
- An older Emthera can remove states when you change the week program there.
- OpenTherm: update both, or gas differs. Night saving stays until the Hub is updated.
- Pair a Bluetooth valve from 1.4.13 again on the Hub, under Settings, Devices.

## Limitations

- Own sensors, Zigbee in Emthera, the new gas count and the quiet thermometer rule were not tried for real.
- Zigbee room control was only tried at our desk, with one valve and a simulated boiler.
- Days gone wrong after a restart do not return.
- Without the Hub's password, you can miss the message when another thermostat stops the Hub.
  A shared address message then never comes at once.
- Pair valves, set the EMS address and choose the boiler on the Hub.

# HA 1.4.13
<!-- user-release-notes:v2:en -->

This version goes with the Hub software 1.4.13. Update the Hub first. Nothing here was seen in a real Home Assistant with a real Hub: see Limitations.

Needs Home Assistant 2026.10.0 or newer.

## New

- Valves paired to the Hub show the same values as a valve behind the Shelly gateway. You pair on the Hub itself, under Settings, Devices. Emthera tells you so.
- The list "What the Hub changed by itself" moves from Learning to Diagnostics. It says the same as on the Hub.
- The line "Comfort and boiler care" under that list is gone. Those settings stay in the Heating and boiler section.
- Messages about a paired valve are the sentences of the Hub, with "on the Hub" added.
- Add a manifold. Choose its valve, probe and plug, and set the highest water temperature for your
  floor. Per room you choose which manifold it is on. The rules are the Hub's own, and so are the sentences.
- When the last room leaves a manifold, Emthera first asks whether the manifold itself may go too.
- Messages about your EMS boiler say what is the matter and what it means for your house. They also say what you
  can do. They are the sentences of the Hub.
- The home card is the same for every house: there is no longer a box for one room.
  In Dutch, hot water now says "3 keer getapt vandaag".

## Fixed

- A room says that it is being heated only while the Hub controls the boiler.
- The message that the Hub waits for your confirmation now says why and what to do. It reads the same on the card and under Repairs.
- After you restore a backup, the message says that every Hub has to confirm the takeover again.
  It also says that the Hub asks your boiler for no heat until you do.

## Updating

- Update the Hub's software to 1.4.13 first, then Emthera in the Marketplace, and restart Home Assistant. If the cards
  look as before, reload the page once.
- With a Hub on 1.4.12 or older the manifold is only shown, and you set it up on the Hub.
- A Hub with the first memory layout is not offered the Hub software 1.4.13. Home Assistant does not say why. The board
  check on the Hub does.

## Limitations

- Tried in tests against a pretended Hub. Not in a real Home Assistant with a real Hub.
- You pair valves, set the Hub's address on EMS and choose the boiler on the Hub only.
- Not changed in Home Assistant: the heating control and the learning, which are in the Hub.

# HA 1.4.12 — the same menu as the Hub, and "Heat now"
<!-- user-release-notes:v2:en -->

This version goes with the Hub software 1.4.12, which brings the Hub's new interface. The Hub and Emthera in Home
Assistant now have the same menu. New in Home Assistant are the card "Heat now" and the boiler you chose on the Hub.
Needs Home Assistant 2026.10.0 or newer. Nothing here was seen in a real Home Assistant with a Hub on 1.4.12: see
Limitations.

## New

- **The card "Heat now".** On the Overview, below the home card: a drawing of the boiler, the manifolds and the
  rooms that get heat, with how far a manifold valve is open. While this card is there, the Overview no longer has
  a block per room; the rooms are in the drawing and on the tab Rooms.
- **"Your boiler" shows the choice of the Hub.** Under "Heating and boiler" the card "Your boiler" shows the make
  and type you chose on the Hub, for EMS and OpenTherm alike, with the button "Open the Hub" to change it. The
  boiler device in Home Assistant takes the name of that boiler.
- **Sharing with Emthera no longer asks for your boiler.** Under Installation the block shows "Your boiler: …"
  above "Yes, share". Without a chosen boiler the Hub sends what it hears from the boiler itself, and the block
  says so. The text you say yes to is not changed.
- **A sensor "Valve open" per manifold with a valve.** It shows how far the valve is open, in percent. It appears
  only with a Hub on 1.4.12.
- **The Settings list is shorter.** A row is a name only; the line of description under each row is gone.
- **The texts name the Hub's new menu.** Where Home Assistant sends you to the Hub, it names the place as the Hub
  now calls it, and the buttons open that place.

## Changed names

- In Dutch the tab "Instellen" is now "Instellingen", the same word as on the Hub. In English it stays "Settings".
- The update entity "Firmware" is now called "Software", and "Radio firmware" is now "Radio chip software". The
  entity ids stay the same.
- The texts say "software" where they said "firmware", "factory password" where they said "default password", and
  "room" everywhere. In English the part "Persons" of a room is now "People".

## Removed

- "Boiler model" in the heating settings. It listed EMS boilers only and was a second place to choose the same thing.

## Fixed

- Nothing that was wrong in 1.4.11 is repaired in the integration in this version.

## Updating

- Update Emthera in the Marketplace and restart Home Assistant. If the cards look as before, reload the page once.
- Update the Hub's software to 1.4.12 from its own page or from the Software entity. With a Hub on 1.4.11 the card
  "Your boiler" asks you to update the Hub, the sharing block works as before, and the places the texts name are
  those of the new menu, which that Hub does not have yet.

## Limitations

- Tried in tests against a pretended Hub, and on Home Assistant 2026.10 and 2026.11; not in a real Home
  Assistant with a real Hub.
- The boiler can be changed on the Hub only, not from Home Assistant.
- Fault codes of an OpenTherm boiler are still shown as a number, without words.
- Not changed in this version: the heating control and the learning. The points listed under 1.4.10 and 1.4.11
  still hold.

# HA 1.4.11 — an OpenTherm boiler like an EMS boiler: faults on the dashboard, boiler settings, hot water today, and nothing drops out after a Hub update
<!-- user-release-notes:v2:en -->

This version treats an OpenTherm boiler on an Emthera Hub the way it treats an EMS boiler, as far as the boiler
allows, and keeps working when the Hub sends something it does not know yet. The new parts need the Hub software
1.4.11. No firmware is part of this release. Needs Home Assistant 2026.10.0 or newer. Nothing here was seen with a real
OpenTherm boiler: see Limitations.

## New

- **Faults of an OpenTherm boiler on the dashboard.** The status-and-faults card now also appears for an OpenTherm
  boiler, and the "Now" card shows a red band with what the boiler reports and the manufacturer's code. "No faults"
  shows only with a fresh value. Without contact, the card says the same sentences as the Hub's own page.
- **Boiler settings for an OpenTherm boiler.** The boiler settings in the menu and in the panel work for an
  OpenTherm Hub as they do for EMS: the hot-water temperature and the highest water temperature for heating, only
  when the boiler itself says it may be set, and between the limits the boiler gives. You watch the boiler and
  confirm within 15 minutes, otherwise the Hub puts the old value back. A row that can only be read says why. If the
  boiler allows nothing, one sentence says so. Every refusal has its own sentence.
- **Hot water today for an OpenTherm boiler.** "Keeping hot water warm today" and the split of the gas appear once the Hub
  could tell tapping from keeping warm, and then they stay.
- **Sharing with Emthera.** After sending there are no tick rows any more, so nothing says "Waiting". The states of
  the read-out use the same sentences as the Hub's page.

## Fixed

- **A newer Hub no longer makes values drop out.** When the Hub sends a number, a word or a field this version does
  not know, only that part is left out and the rest is used. Before, one unknown value could make the whole message
  be refused, and burner starts and running times went missing.
- A sensor for an unknown boiler number that you switched on yourself no longer disappears at the next read-out.
- A manual pump state that Home Assistant does not know no longer shows as "Automatic".

## Updating

- Update Emthera in the Marketplace and restart Home Assistant. If the cards look as before, reload the page once.
- Update the Hub's software from its own page or from the Firmware entity, as before.
- With a Hub on 1.4.10 the new parts do not appear. This version was not tried on a real Hub with 1.4.10.

## Limitations

- Everything about OpenTherm was tried only against made-up boilers and in tests, not on a real boiler and not in a
  real Home Assistant with an OpenTherm Hub.
- The highest water temperature for heating was never written to a real boiler. If you set it lower than the water
  your house needs, the house does not get warm; the screen warns before you save.
- With OpenTherm the Hub can tell tapping from keeping warm only when the boiler reports a moving flow of hot water.
  Without it the kind stays unknown and the two extra values do not appear.
- A new installation with an EMS boiler shows three hot-water sensors up to two minutes later than the rest.
- For a Hub that moved from EMS to OpenTherm, an old EMS message left on the message server can show a settings row
  that says "update the Hub".
- The hot-water target of an OpenTherm boiler still has another name than the one of an EMS boiler.
- After a restart of the Hub, values that do not change may read "unknown" for some minutes; how long was not
  measured.
- Not changed in this version: the heating control and the learning. The points listed under 1.4.10 (a pump switch
  after a short Wi-Fi hiccup, the boiler's learned lowest water temperature, the day overview after a restart) still
  hold.

# HA 1.4.10 — linking to a Hub without a detour, a clearer overview, OpenTherm on the Hub, and fewer false "not available"
<!-- user-release-notes:v2:en -->

This version links to an Emthera Hub with fewer steps, makes the overview and the boiler texts plainer, follows the
Hub's OpenTherm pages, and no longer shows a short hiccup of the Hub as "not available". It works with the Hub
software 1.4.10 and with firmware 1.4.6 on the BBQKees Gateway E32 V2. No firmware is part of
this release. Needs Home Assistant 2026.10.0 or newer.

## New

- **Linking a Hub.** Home Assistant puts the MQTT login on the Hub itself and finishes the first link after the Hub
  restarts. A Hub that says its MQTT connection works keeps its own settings.
- **Overview.** There is one heating-curve line, the one the Hub asks. A cold morning says only what happened. The
  weather line names a reason for a higher water temperature only when the Hub gives one. The "Now" part no longer
  disappears, and the Diagnostics tab says when and why the Hub last started. If the Hub started again from the
  standard heating curve, one sentence says so.
- **Gas.** The number is called "Gas of the boiler today". With a gas meter and gas the boiler does not explain, the
  card adds "Other gas use today" (for example a gas fire or a cooker). Entities stay; days from before the update are
  not recalculated.
- **OpenTherm Hub.** The panel shows a boiler fault and a maintenance message the way it does for an EMS boiler, and no
  "H code". Numbers the Hub does not know become sensors only when you switch them on, per number, in the Hub's page.
  The diagnostics file lists the boiler's rows and what the boiler says about itself.
- **Updating the Hub's software** is offered up to the room the Hub reports for its update slot.
- **Texts.** Dutch room texts say "kraan" instead of "klep". Notification texts no longer repeat their title, and four
  causes read better. A valve shows by its name in a room's setup.
- **Sharing with Emthera (only if you switch it on).** On the Hub's Boiler page you can share boiler data with
  Emthera: half an hour of recording, then a short report each night. Home Assistant shows what the Hub's page shows,
  and asks nothing while sharing cannot work. What you typed yourself never goes along. One switch turns it all off.
  This needs a Hub with an access code; without one the question does not appear. It was seen on a test board with a
  made-up EMS boiler; the nightly report and a real receiver were not.

## Fixed

- **A short hiccup of the Hub** no longer makes entities "not available": that happens only after about 3.5 minutes
  without a sign of life. The notice "Hub does not report" stays away for a short hiccup. A change you make during a
  hiccup says "The Hub did not answer, so nothing was changed."
- **The panel tries a failed read of a settings section again** by itself, and says so.
- **Notification texts** no longer repeat their first sentence.

## Updating

- Update Emthera in the Marketplace and restart Home Assistant. If the cards look as before, reload the page once.
- Update the Hub's software from its own page or from the Firmware entity, as before.
- The new parts (OpenTherm in the panel, sharing, the higher update limit) need Hub software 1.4.10. With a Hub on
  1.4.9 this version was not tried.

## Limitations

- OpenTherm was tried only against made-up boilers and in tests, not on a real boiler and not in a house.
- Not tried in a real house with the new linking.
- After a short Wi-Fi hiccup a pump switch can stay wrong for about a minute and a valve for about ten minutes (read
  from the code, not measured).
- The boiler's learned lowest water temperature is not repaired: only a cold radiator room is no longer held back by it.
- The day overview that came back from an older copy after a restart: the cause is not proven; the Hub now writes one
  log line per reason.
- If you go back from Hub software 1.4.10 to 1.4.9 and use 1.4.9's old button to go forward again, learned values can
  be lost. Go forward with "Update firmware" instead.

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
- Not moved yet: the steps are on the front page of the old repository:
  https://github.com/dielessen/openthermostat-ha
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

You do not update, you move. The steps are on the front page of the old repository:
https://github.com/dielessen/openthermostat-ha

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
