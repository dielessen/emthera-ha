<div align="center">

![Emthera](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/brand/logo_plate.png)

</div>

<div align="center">

[English](https://github.com/dielessen/emthera-ha) · [Nederlands](https://github.com/dielessen/emthera-ha/blob/main/README.nl.md)

</div>

# Emthera for Home Assistant

Emthera is a thermostat for your central heating. The Hub is a small box next to your boiler. It heats every room on its
own week program. It learns for every room how early to start heating.

This integration brings the Hub into Home Assistant. You get a thermostat per room, a week planner card, your boiler's
values and a dashboard.

**Status.** The Emthera Hub is in development and not for sale yet. See [emthera.nl](https://emthera.nl). This
integration is for the Emthera Hub.

The Hub's manual is at [emthera.nl/en/manual](https://emthera.nl/en/manual). The older BBQKees Gateway E32 V2 is not a
Hub and gets nothing new from Emthera.

The heating runs in your own home and needs no cloud account.

## What you need

- A Hub, connected to your boiler. The Hub's software is not on GitHub.
  [emthera.nl/firmware](https://emthera.nl/firmware) says where it comes from.
- A boiler: see "Verified and not verified" below and the [boilers page](https://github.com/dielessen/emthera-ha/blob/main/docs/BOILERS.md).
- A temperature for every room: a Bluetooth thermometer, or a sensor or thermostat that is already in Home Assistant.
- **Home Assistant 2026.10.0 or newer**, with an MQTT broker and the MQTT integration. For the broker you can use the
  Mosquitto broker app. Adding the integration in the Marketplace needs a GitHub account.
- A 2.4 GHz Wi-Fi network or an Ethernet cable.

## What it does

**Your rooms**

- A thermostat per room with Comfort, Eco, Night and Boost.
- A week program per room, set in a planner card: drag a time, copy a day.
- Away and holiday modes: when everyone is out the rooms go cooler. A summer mode keeps the heating off and leaves hot
  water on. While the Hub controls your boiler, a room below 8 °C still asks for heat.
- A room can go back to a set temperature at a fixed time. A room can also heat along only: above 8 °C it never asks for heat itself.
- Window and door contacts pause a room while a window is open.
- Radiator valves per room: any valve Home Assistant knows, and Zigbee2MQTT valves that the Hub drives itself.
- Optional Shelly devices for a floor pump and floor heating valves.

**Learning**

- The Hub learns per room how fast it warms up and cools down. It uses that to decide when to start heating. "What
  the thermostat has learned" says what it changed, in plain words.

**Your boiler**

- Water temperatures, pressure, burner starts and hot water use, and the boiler's display code in words. A problem
  shows up under Repairs.
- Gas use for heating and hot water, if you have a gas meter in Home Assistant.

**In Home Assistant**

- A ready-made dashboard, messages to the phones you choose, and the battery state of your sensors and valves.
- A daily backup of all the Hub's settings, which you can put back on a replacement Hub.
- Updates of the Hub's software from Home Assistant, in Settings → Updates.
- The Hub keeps heating on its own program when Home Assistant is offline.
- English and Dutch.

## Verified and not verified

- **EMS boilers** are the Bosch group (Bosch, Junkers, Buderus, Nefit). The Hub controls such a boiler after your own
  confirmation. After that you can run an attended boiler test.
- **EMS+ boilers** are read, not controlled, until their model is verified. Today none is.
- **OpenTherm boilers** can be read, because they describe themselves. The Hub is built to control OpenTherm boilers. This has not been tested on a real boiler yet.
- The [boilers page](https://github.com/dielessen/emthera-ha/blob/main/docs/BOILERS.md) lists the families. Per family it says what is known. That can be the maker
  saying it has the connection. It can also be a reading by a Hub, or a test on a real boiler.

## Screenshots

These use made-up example data, not a real home.

![The Emthera dashboard in Home Assistant: the house card, the rooms, today and the house](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-dashboard-1414.png)

![The week planner card in Home Assistant](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-week-card-1414.png)

<details>
<summary>More screenshots</summary>

![The Boiler tab: what the boiler does now, then what you need first](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-dashboard-boiler-1414.png)

![The Learning tab: what the Hub knows, the heating curve and yesterday in figures](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-dashboard-learning-1414.png)

![The Hub Overview with rooms and the boiler](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/hub-overview-1414.png)

![The rooms on the Hub](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/hub-rooms-1414.png)

![The Hub Boiler page](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/hub-boiler-1414.png)

![The dashboard on a phone in the dark theme](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-dashboard-phone-dark-1414.png)

![The Hub Overview on a phone in the dark theme](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/hub-overview-phone-dark-1414.png)

</details>

## Install

1. Set up the Hub and connect it to your Wi-Fi and your MQTT broker. The
   [manual](https://emthera.nl/en/manual) explains how.
2. In Home Assistant, open Settings → Marketplace. Choose "Add from link" at the top right and enter `https://github.com/dielessen/emthera-ha`.
   If it asks for a type, pick Integration.

   "Add from link" needs a GitHub account connected to the Marketplace. Search for Emthera, choose Install and restart
   Home Assistant. Home Assistant 2026.10 has no Marketplace.
   There you copy `custom_components/emthera` from the [newest release](https://github.com/dielessen/emthera-ha/releases) by hand. Then restart.
3. Go to Settings → Devices & services → Add integration → Emthera and follow the steps.

The Hub then guides you further. It only controls your boiler after you confirm. After that you can run a short
boiler test.

With EMS, your old thermostat can stay connected until you confirm. The Hub can run beside it first and asks the
boiler for no heat. With OpenTherm the Hub takes the place of your old thermostat. Your home is then not heated until
you confirm.

## Coming from OpenThermostat?

Emthera was called OpenThermostat before. The integration has a new repository. You do not update it. You move to the
new one.

Your devices, entities and history stay as they are. Your settings, learned data and automations stay too.

The Marketplace cannot update an integration that changed its name. Do not press Update or Install on the old
OpenThermostat entry. The steps are on the [front page of the old repository](https://github.com/dielessen/openthermostat-ha).


## Help and more information

- [Manual of the Hub](https://emthera.nl/en/manual)
- [Boilers](https://github.com/dielessen/emthera-ha/blob/main/docs/BOILERS.md) and [devices it works with](https://github.com/dielessen/emthera-ha/blob/main/docs/DEVICES.md)
- [Release notes](https://github.com/dielessen/emthera-ha/blob/main/RELEASE-NOTES.md)

Questions or problems? [Open an issue](https://github.com/dielessen/emthera-ha/issues). It helps to add the diagnostics and the software version of
the Hub. You find the diagnostics under Settings → Devices & services → Emthera → ⋮ → Download diagnostics.

## Open source, and what is not

This integration is open source (MIT licence, see [LICENSE](https://github.com/dielessen/emthera-ha/blob/main/LICENSE)). The Hub's own software is not
open source. Each version here is exactly the released package of that version, checked against its SHA-256 list.

Emthera is an independent project. It is not made or supported by BBQKees Electronics. It started as
[OpenThermostat by Pawel Filipczak / intuibase](https://github.com/intuibase/open_thermostat). Further development and
releases are by Emthera.
