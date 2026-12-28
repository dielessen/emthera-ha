# Devices: what Emthera reads, and how sure we are

> **The Hub's software and the project's main repository are not public.** The Hub's software is not on GitHub.
> [emthera.nl/firmware](https://emthera.nl/firmware) says where it comes from. The Hub's manual is at
> [emthera.nl/en/manual](https://emthera.nl/en/manual). A few references to pages that are
> not public have no link. Questions or problems: [open an issue](https://github.com/dielessen/emthera-ha/issues).

[Nederlands](DEVICES.nl.md)

Emthera works with devices of many brands. This page says which routes work for any device, which devices
we have tested and how: **verified with a real capture** (what a real device sent, kept as a test), or **built from
the device description, not yet confirmed** (made from what Zigbee2MQTT or Home Assistant says the device sends). Every
device in the table below is a test that runs on every build, so a change that would stop reading it is caught
before a release.

Your device is not in the table, or not read well? [Add a device: send a capture](ADD-A-DEVICE.md). It takes a few
minutes, and from then on every build is tested against your device.

## Any device, through Home Assistant

These routes do not depend on the brand:

- **Radiator valve**: any valve Home Assistant knows as a `climate` entity (ZHA, Z-Wave, Zigbee2MQTT, Shelly, a cloud
  integration). Choose it in the room's form, section Radiator valves; Home Assistant then drives it on the Hub's
  rules. Its target temperature comes from the entity's `temperature`, or from `target_temp_low` when the device has
  only a temperature range. Its battery comes from a battery sensor on the same device, its opening from a position
  sensor when it has one.
- **Set with** (the thermostat or knob you set a room with): any `climate`, `number` or `input_number` entity.
  A thermostat with only a temperature range (such as the Bosch Room thermostat II) works through its
  `target_temp_low`.
- **Thermometer**: any Home Assistant temperature sensor, or a Bluetooth thermometer the Hub hears itself (pvvx,
  Shelly H&T, Xiaomi). A [Zigbee thermometer](#pairing-zigbee-devices-with-the-hub) paired with the Hub works too.
- **A thermometer that sends no new temperature** (integration 1.4.14). Through Home Assistant it still counts while
  its device reports humidity, air pressure, battery or voltage. Such a report may be at most three hours old. This
  lasts at most ten hours after the last temperature report.
  - It stops when the room has asked for heat for three hours on end. The thermometer counts again after its next
    temperature report.
  - Does the room have a second working thermometer? Then the old rule of three hours applies.
  - A device with more than one thermometer does not get this extra time.
  - The downside: a stuck temperature can make a room warmer or colder for longer than before.

## Zigbee2MQTT valves the Hub drives itself

For the valve models it knows (Bosch BTH-RA, Sonoff TRVZB, Sonoff TRV Gen2, Tuya TV02), the Hub talks to Zigbee2MQTT
on the same MQTT broker itself, also when Home Assistant is away. For any other Zigbee2MQTT valve choose **Other
(target temperature only)**. It reads the common names in this order and uses the first one the valve sends:

- target temperature: `occupied_heating_setpoint`, then `current_heating_setpoint`; the Hub writes the target temperature
  under the name the valve itself uses;
- opening: `position`, then `pi_heating_demand`; only shown, the boiler never relies on the opening of a valve the
  Hub does not know;
- battery: `battery` (a percentage) and `battery_low` (a flag);
- mode: `system_mode`, then `preset`; only to see that someone switched the valve off, which the Hub then leaves
  alone.

A message the Hub cannot read (too large, cut off, not a device state) is never dropped: the Hub's
**Diagnostics → Diagnostics and system log** and Home Assistant's **Diagnostics** tab (Connection with the Hub) say
"Messages the Hub could not read since it started: 3, last: zigbee2mqtt/…, too large (7.1 KB)". Put that line in your report.

## Pairing a Shelly radiator valve directly with the Hub

The Hub can pair a Shelly radiator valve itself, without a Shelly gateway and without the Shelly app. You can pair up to eight valves this way. This is the normal way for a Shelly radiator valve.

**What you need**

- A Shelly BLU TRV, a Shelly radiator valve with Bluetooth.
- Software 1.5.0 or newer on the valve. The first screen says so too: "The valve needs software 1.5.0 or newer. Update it with the Shelly app first." If the valve is older, the Hub says: "This valve has software that is too old. Update it to 1.5.0 or newer with the Shelly app, then search again."
- A room in the Hub. If there is none yet, add one first on the **Rooms** page.

**Pairing**

1. Open **Settings → Devices** and tap **Add a device**. Choose **Radiator valve**.
2. Put the valve next to the Hub. Tap **Search**.
3. Choose your valve. Do you see more valves? Those are other Shelly valves in your home. Yours is next to the Hub and on top.
4. Press the button on the valve once, briefly. Then tap **Pair**. The valve is ready to pair for 30 seconds after you press.
5. Does the valve ask for a code? Enter it. You find it in the valve's manual.
6. Give the valve a name and a room, and tap **Save**.

Your valve is now in the list of **Devices**, and in its room. The Hub switches on driving the valves in that room by itself. If the Hub drives the valves, it says: "Saved. The Hub now drives the valves in (the room)." Otherwise it says: "Saved. The Hub drives the valves only when it also drives the boiler. It does not do that now." If the Hub does not control the boiler itself, a valve keeps its last temperature. If there were valves in that room that the Hub did not drive on purpose, it drives those from now on too. You can switch it off on the page of the room.

**If it does not work**

- "No valve found." Put the valve next to the Hub, check that it has a battery and search again.
- "Pairing did not work." Press the button on the valve once and try again.
- If it fails twice, the screen says: "Put the valve back to its factory settings: hold its button for 30 seconds. The valve then forgets all its settings."
- "This valve asks for a code that the Hub cannot use." You can use such a valve through a Shelly gateway: add the gateway under **Shelly device**.
- "You have already paired 8 valves directly with the Hub. You cannot pair more." This is said before the search. Remove a valve in the list first.

**A valve that used to hang behind a Shelly gateway**

After pairing, the Hub asks: "Did you already use this valve through the Shelly gateway? Then choose which valve it was." The room and the settings move along and the old valve leaves its room. The old valve is then still listed with the gateway. Open **Devices**, tap the gateway and remove the old valve there with the × button. If you do not, the valve is in the list twice.

**What the state of a valve means**

Every valve in the list of **Devices** has a state; if it is not good, it shows briefly in the list. Tap the valve for the explanation.

| State | What it means | What you do |
| --- | --- | --- |
| Bluetooth not working | Bluetooth of the Hub is not working now, so the valve gets no new temperature. | If it stays like this, restart the Hub. |
| Own Wi-Fi network on | The Hub is broadcasting its own Wi-Fi network, so the valve gets no new temperature. | Nothing. It works again once the Hub is on your network. |
| Needs new software | The valve has software that is too old and is no longer paired with the Hub. | Update the valve with the Shelly app, then pair it again. |
| Pairing needed again | The valve is no longer paired with the Hub. | Tap **Pair again**. |
| No more changes today | The Hub has already adjusted this valve many times today and saves the battery. The valve keeps its last temperature. | Nothing. |
| Not answering | The Hub tried twice in a row to send this valve a command and got no answer. | Check its battery. If that does not help, the valve may be too far from the Hub. |
| Not heard now | The Hub is not listening to Bluetooth now, so it does not hear this valve. | Under **Settings → System → Network → Advanced**, set the Bluetooth scan time (s) to 1 second or more. Or tap **To Network**. |
| Not heard for (a time) | The Hub has not heard this valve for a while. | Check its battery. If that does not help, the valve may be too far from the Hub. |

**Pairing again and removing a valve**

Tap the valve in the list. There you find **Pair again** and **Remove valve**. When you pair again you choose the same valve; it keeps its name and its room. When you remove it, the Hub takes the valve out of its room. To use it again, pair it again. A valve the Hub has forgotten stays in the list with the state that belongs to it.

**After the update to 1.4.14**

Did you pair a valve directly with the Hub on version 1.4.13? Then it shows **Pairing needed again**. Tap the valve and tap **Pair again**.

**What does not work**

- A valve paired directly with the Hub can only be a radiator valve in this version.
- Keeping open only works for a valve behind a Shelly gateway. If it is on for the old valve, the Hub refuses the move. On the **Rooms** page, in that room, switch off "Keep this radiator open as the water's path".
- The valve of the manifold stays on its gateway.
- The Hub does not know how far this valve is open. It only gives the valve a temperature.

## Pairing Zigbee devices with the Hub

The Hub can pair a Zigbee radiator valve or thermometer itself. You need no Zigbee2MQTT and no Home Assistant. You pair on the Hub's page, not from Home Assistant.

For a Shelly radiator valve, **Radiator valve** above is the normal way. Choose Zigbee for a Zigbee thermometer, another Zigbee valve, or a Shelly valve you want on Zigbee.

**What you need**

- A Zigbee valve or thermometer. We tried the Shelly BLU TRV and the Sonoff SNZB-02LD, on a board on the desk. Other devices have not been tried.
- New software for the radio chip. You install it once, with one press.
- A room in the Hub, or a Zigbee thermometer to make a new room with.

**Pairing**

1. Open Settings → Devices and tap Add a device. Choose Zigbee device.
2. Does the screen say that the radio chip needs new software first? Tap To Software update, then Update radio chip. Come back when it is done.
3. Put the device near the Hub and tap Start pairing.
4. Set the device to pairing. For a Shelly valve, press the reset button three times briefly, only once. For a Sonoff thermometer, hold the button under the battery cover for 5 seconds.
5. Choose a room for the device. Then tap Save.

![Pair a Zigbee device: New room is chosen for a thermometer, with the room's name](img/screenshots/hub-zigbee-new-room-1414.png)

**A new room with a Zigbee thermometer**

For a thermometer you can also choose New room and type the Room name. The new room is set to radiators. Does it have floor heating? Change that on Rooms.

When you add a room on Rooms, you can also choose Zigbee thermometer as the source. You see this choice when a paired thermometer has no room yet.

Do you pair a valve before there is a room? Then the Hub says: "First pair a thermometer and give it a new room. Then choose that room for this valve."

The Hub takes up to 8 Zigbee devices. A device without a room leaves the network by itself after a while. A Zigbee valve regulates with its own temperature sensor. The thermometer of the room decides whether the room asks the boiler for heat. To remove a device, tap it in the list and then tap Remove.

A Zigbee valve on batteries sleeps. A command therefore sometimes reaches it only after a few minutes. Is the valve set to off while the room wants warmth? Then the Hub sets it to heating again.

Does the valve stay off all the same? Then the Overview says: "The valve in {room} is switched off at the valve itself. Look at Devices."

**Starting over with Zigbee**

Open **Diagnostics → Diagnostics and system log** and tap **Start over** under Zigbee. This erases the Zigbee network and removes all your Zigbee devices. Pair each device again afterwards. Your Bluetooth valves stay.

**Software for the radio chip**

The radio chip is there for Zigbee only. Its software travels along inside the software of the Hub, so you do not download anything.

If Software update says under Radio chip that new software is ready, tap Update radio chip. Until the update is done, Zigbee devices do not work. Bluetooth valves and the heating carry on.

## The device matrix

The table is generated from the test collection (`test/fixtures/devices/`) by `tools/dev/device_matrix.py`, so it
says exactly what the tests hold.

<!-- BEGIN device matrix: generated by tools/dev/device_matrix.py from test/fixtures/devices; do not edit -->

### Radiator valves

| Device | How it is connected | Status | What the Hub reads | Known limits |
| --- | --- | --- | --- | --- |
| Bosch BTH-RA (Radiator thermostat II) | Zigbee2MQTT, read by the Hub as `bosch_bth_ra` or as a Home Assistant climate entity | Built from the device description, not yet confirmed | target temperature; opening; battery %; its own temperature; mode | operating_mode pause is its own window detection: the Hub leaves it alone. |
| Sonoff TRV Gen2 (TRV-ZBT) | Zigbee2MQTT, read by the Hub as `sonoff_trv_zbt` | Verified with a real capture | target temperature; battery %; its own temperature; mode; sensor choice | No valve position: heating/idle_valve_position are limits, not a readback, so it cannot be driven by position and the Hub drives it by temperature, on purpose. Needs Zigbee2MQTT 2.12.1 or later. Its whole state is 2.2-2.4 KB: read since software 1.4.4 (up to 6 KB); software 1.4.3 dropped it (#15). |
| Sonoff TRV Gen2 (TRV-ZBT), update on offer | Zigbee2MQTT, read by the Hub as `sonoff_trv_zbt` | Verified with a real capture | target temperature; battery %; its own temperature; mode; sensor choice | No valve position: heating/idle_valve_position are limits, not a readback, so it cannot be driven by position and the Hub drives it by temperature, on purpose. Needs Zigbee2MQTT 2.12.1 or later. Its whole state is 2.2-2.4 KB: read since software 1.4.4 (up to 6 KB); software 1.4.3 dropped it (#15). |
| Sonoff TRVZB | Zigbee2MQTT, read by the Hub as `sonoff_trvzb` or as a Home Assistant climate entity | Built from the device description, not yet confirmed | target temperature; battery %; its own temperature; mode; sensor choice | No valve position (valve_opening_degree is a limit); driven by temperature. Older Zigbee2MQTT names the sensor select external/internal: the Hub reads both. |
| Tuya TV02 (TS0601) | Zigbee2MQTT, read by the Hub as `tuya_tv02` or as a Home Assistant climate entity | Built from the device description, not yet confirmed | target temperature; low-battery flag; its own temperature; mode | A low-battery flag only, no battery percentage. No valve position; driven by temperature. |

### Setting devices

| Device | How it is connected | Status | What the Hub reads | Known limits |
| --- | --- | --- | --- | --- |
| Bosch Room thermostat II (BTH-RM) | Zigbee2MQTT or any integration, as a Home Assistant climate entity | Verified with a real capture | target temperature from `target_temp_low` (a temperature range only) | A temperature range only (supported_features 386): the target temperature is target_temp_low (the Bosch's occupied_heating_setpoint), target_temp_high its cooling setpoint; read so since integration 1.3.0, on the room card since 1.4.4 (#16). The Hub test also reads its Zigbee2MQTT state as an unknown valve (model generic). |

### Thermometers

| Device | How it is connected | Status | What the Hub reads | Known limits |
| --- | --- | --- | --- | --- |
| Aqara Climate Sensor W100 (TH-S04D) | Zigbee2MQTT or any integration, through its Home Assistant temperature sensor | Verified with a real capture | room temperature through Home Assistant | The Hub test also reads its Zigbee2MQTT state as an unknown valve (model generic): target temperature, battery, mode. |
| Sonoff SNZB-02B | Zigbee2MQTT or any integration, through its Home Assistant temperature sensor | Verified with a real capture | room temperature through Home Assistant | none known |
| Sonoff SNZB-02UL | Zigbee2MQTT or any integration, through its Home Assistant temperature sensor | Verified with a real capture | room temperature through Home Assistant | none known |

### Boilers

| Device | How it is connected | Status | What the Hub reads | Known limits |
| --- | --- | --- | --- | --- |
| Nefit EcomLine HRC 22H | EMS Classic behind a Bosch EasyControl Adapter (0x08) | Verified with a real capture | The boiler's 0x18 and 0x34 broadcasts with a tap and a keep-warm episode (test_dhw_episodes); the Hub has driven it since 1.0. | none known |
| Nefit TopLine AquaPower+ HRC 25/CW6 | EMS Classic, connected to EMS directly (product 115, version 3.6), with a hot water storage tank | Verified with a real capture | The boiler's UBAMonitorFast (0x18) and UBAMonitorWW (0x34) broadcasts, hot water with a storage tank (test_dhw_episodes). | Only the boiler's 0x18 and 0x34 lines of the recording are kept here. |

<!-- END device matrix -->

### One address per device

On the EMS wires every device has its own address, and the Hub uses one. A device with the same address as the Hub
stops the Hub from sending anything to the boiler. That can be an EMS-ESP or a mechanic's tool. The Hub then says
*Another device on your boiler uses the same address as the Hub.*

First unplug the boiler. Then take a photo of the wires on that other device. Are you taking wires off the boiler?
Photograph those terminals too. Disconnect that other device from the boiler and plug the boiler in again. Not sure? Ask
your installer.

The Hub tries again by itself when that device has been quiet for ten minutes. It does that at most three times
after each start. After that it shows Control again, on the Hub page and at the Hub device in Home Assistant.
Do you not want to wait? Then restart the Hub. Does the message say the Hub can ask your boiler nothing? Then only a
restart helps.

Can you not disconnect the device? Then give the Hub another address. Tap Choose address, or go to Settings →
Installation → Run the installation again, to *Address of the Hub on EMS*. The Hub restarts by itself when you save.

That field is only there on a Hub with an EMS boiler. You can change it while the Hub does not control the boiler. You
can also change it while another device uses the address of the Hub. The Hub sends nothing then anyway.

On a new address you confirm again that the Hub may control the boiler. Only then does it control it. A change of
connection keeps the saved address.

Do you go back to older software? Then the old address counts again. A device on that address can stop the Hub again.
After a new update the Hub starts on the saved address again.

*For the installer:* do you go back to the old address while the new address is locked? Then the confirmation of the
old address counts again at once. The boiler may still hold a heat request from the new address.
