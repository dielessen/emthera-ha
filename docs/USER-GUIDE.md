# Emthera user guide

> **The firmware and the project's main repository are not public.** The firmware is not on GitHub;
> [emthera.nl/firmware](https://emthera.nl/firmware) says where it comes from. The Home Assistant
> integration is installed and updated through the Marketplace as described. A few references to pages that are
> not public have no link. Questions or problems: [open an issue](https://github.com/dielessen/emthera-ha/issues).

This guide sets up your thermostat, step by step. Follow the steps in order.
Each step says what to do, what you see, and what to do if it fails.

Emthera was called OpenThermostat before; if you know it by that name, you are in the right place, and nothing you set up changes.

The device is called **the Hub**. A BBQKees Gateway E32 V2 that runs this
software is a Hub too; this guide says "E32 V2" only where it means that
hardware.

**Entity IDs in this manual.** Home Assistant builds an entity's ID from the
device's name. An installation made with this version names the device
"Emthera Hub", so its IDs contain `emthera_hub`, for example
`sensor.emthera_hub_…`. An installation made before the name changed keeps the
IDs it has, and those contain `openthermostat_hub` or, older still,
`openthermostat_e32`: an update does not rename them, so history, statistics and
automations keep working. Where this manual shows an entity ID, the middle part
is `emthera_hub`, `openthermostat_hub` or `openthermostat_e32`, depending on
when the integration was installed here; the manual shows the ID a new
installation gets. Only the
optional **Tidy entity IDs** (Settings → Installation) renames IDs, and only
after you confirm.

Want to know how something works, or every detail? See the
[reference](USER-GUIDE-REFERENCE.md).

## What you get

- A thermostat on the Hub that controls your boiler, also without internet.
- A week program for every room, set in a simple planner.
- Warm rooms at the times you choose: the Hub learns when to start.
- Water no warmer than needed, so your boiler uses less gas.
- A clear dashboard in Home Assistant that warns you when something is wrong.

## Before you start

Check these first. Each line says how.

- [ ] **An E32 V2 with the Emthera software.** Check: when switched on,
  the Wi-Fi network **OpenThermostat-xxxxxx** appears. Not installed yet? See
  [installing the software](INSTALL.md#2-install-the-software-on-the-e32-first-time-over-usb).
- [ ] **The Hub is connected to your boiler.** Check: the boiler cable is in, and
  the boiler is on. How: [connect the Hub to the boiler](INSTALL.md#6-connect-the-hub-to-the-boiler).
- [ ] **An EMS Classic boiler** (also called EMS 1.0), for example behind a Bosch
  EasyControl Adapter. Check: your installer or boiler manual says EMS, not EMS+.
  An EMS+ boiler? On the Emthera Hub the boiler you choose in the installation
  decides how the Hub controls it. An E32 V2 reads an EMS+ boiler and does not
  control it. See [an EMS+ boiler](#an-ems-boiler-watch-test-and-share).
- [ ] **A 2.4 GHz Wi-Fi network.** Check: you know its name and password.
- [ ] **Home Assistant 2026.10.0 or newer.** Check: **Settings → About**.
- [ ] **The message broker (Mosquitto) that Home Assistant uses.** It carries the
  messages between the Hub and Home Assistant. Check: **Settings → Devices &
  services** lists **MQTT**. Not yet? See
  [set up the broker](INSTALL.md#81-a-broker-and-home-assistants-mqtt-integration).
- [ ] **The Marketplace** (Home Assistant 2026.11 or newer). Check: **Settings → Marketplace** opens. On 2026.10 or older you need **HACS** instead; check that it is in the sidebar.
- [ ] **A thermometer for each room.** A Bluetooth thermometer, or a sensor or
  thermostat already in Home Assistant. Check: it shows a temperature.

Good to know:

- Keep your old thermostat connected for now. The Hub does not control the boiler until you confirm the takeover (step 14).
- Home Assistant is optional. Steps 1 to 6 also work without it.
- Steps 1 to 12 take about an hour and a half. Step 14 takes 30 minutes.
- Shelly devices for a floor pump and valves are optional: steps 17 to 19.

## Step by step

### 1. Connect the Hub to your Wi-Fi

**Do**

1. Switch on the Hub. The Wi-Fi network **Emthera-xxxxxx** appears (an E32 V2 shows **OpenThermostat-xxxxxx**).
2. Join that network with your phone or laptop. The password is `emtherahub` (an E32 V2: `openthermostat`).
3. The page **Connect to your WiFi** opens. If not, open `http://10.10.10.1/`.
4. Choose **Find networks** and pick your home network.
5. Type the **WiFi password** and choose **Connect**.

**You see:** **WiFi connected**, with the Hub's address, for example
`http://192.168.1.50`. Bookmark it. Then join your home network again.

**If not:** the setup network closes after about 15 minutes. Unplug the Hub and
plug it in again. Only 2.4 GHz networks are listed.

### 2. Sign in and choose your own password

**Do**

1. Open the Hub's address in your browser.
2. Sign in with user `admin` and password `admin`. The sign-in page shows the
   software version at the bottom. (After too many wrong attempts it says how many
   seconds to wait.)
3. The page asks you to **Choose your own password**. Type it twice (8 to 64
   characters).
4. Choose **Save password**. Write the password down: Home Assistant needs it.

**You see:** the **Overview** page. The menu reads **Overview**, **Rooms**,
**Boiler**, **Learning**, **Diagnostics** and **Settings** (on a phone **Learning** and
**Diagnostics** are under **More**).

**If not:** forgot the password? You can [reset it over USB](INSTALL.md#16-forgotten-password-and-wi-fi-recovery-over-usb).

### 3. Set the time zone

Week programs follow the Hub's own clock. So it must know your time zone.

**Do**

1. Open **Settings → System → Network**.
2. In **Time**, choose your **Time zone**. Or choose **Use this time
   zone** if offered.
3. Choose **Save settings** at the bottom. Choose **Restart now** to let the Hub restart.

**You see:** after the restart, your time zone is still selected.

**If not:** is your time zone not in the list? See
[the time zone](USER-GUIDE-REFERENCE.md#the-time-zone).

### 4. Let the Hub listen to your boiler

A new Hub does not listen to the boiler yet. Listening does not control the boiler:
the Hub controls it only after you confirm the takeover. It does ask the boiler
for a few settings and its name.

**Do**

1. Open **Settings → System → Network** and, near the bottom, **Advanced**.
2. Tick **EMS on**. Choose **Save settings** and let the Hub restart.
3. Open **Settings → Heating and boiler → Choose and connect the boiler**. Under **Your boiler**, choose **Choose the type** (or
   **Choose another boiler**). The step **Choose your boiler** opens: choose
   the brand, then the type. Is your boiler not in the list? Choose **My boiler
   is not in the list**. Choose **Next**. The type is only a name, and it says
   which table explains the **Display code**; the boiler you choose in the
   installation decides how the Hub controls it.

Does your boiler use OpenTherm instead of EMS, or the other way round? Choose **Change the connection** under **Your boiler**; the Hub lets you do that as long as it does not control the boiler. Your choice of boiler is cleared then: you choose your boiler again.

**You see:** temperatures and status on **Diagnostics → All boiler data**, the
**Display code** in words. After about 10 minutes,
**Choose and connect the boiler** names your boiler. See
[does the Hub know your boiler?](#does-the-hub-know-your-boiler)

**If not:** no values after five minutes? Check the boiler cable and that the
boiler is on. Not every boiler reports every value; see
[your boiler on the bus](USER-GUIDE-REFERENCE.md#your-boiler-on-the-bus).

### 5. Pair a Bluetooth thermometer

Skip this step if your rooms use sensors or thermostats in Home Assistant.

**Do**

1. Place the thermometer in the room. Keep it away from radiators, windows and sun.
2. In Home Assistant, open the Emthera dashboard, tab **Settings →
   Devices → Bluetooth sensors**, and choose **Pair a sensor**. The Hub starts
   listening by itself for about 30 seconds ("Searching nearby…"). Wake the
   sensor if needed; **Search nearby** looks again.
   (Not connected to Home Assistant yet? On the Hub open **Settings → Devices**
   and choose **Add a device**, then **Bluetooth sensor**; the steps are the
   same.)
3. Under **Choose your sensor**, choose your thermometer: the list shows its
   name, address and signal strength. A sensor that is already paired says
   **Already added**. Give it a clear name in **Name**, such as "Living room
   thermometer".
4. Check **Sensor type** (**pvvx**, **Shelly H&T** or **Xiaomi**; the screen
   guesses it from the device name and says so). Fill in the key (bindkey)
   only if your thermometer uses encryption.
5. Choose **Pair**. The Hub restarts by itself after about 30 seconds.

**You see:** "Living room thermometer paired." with the restart notice, and the thermometer in the
list of Bluetooth sensors with its temperature.

![Settings → Devices → Pair a sensor: the sensors the Hub hears, with signal strength and sensor type](img/screenshots/ha-dashboard-settings-pairing-141.png)

The Hub's own page is the second way, and the only one without Home Assistant.

![The Hub Devices page, the second way to pair: the Bluetooth sensors, the Shelly devices and the devices on the boiler bus](img/screenshots/e32-devices-144.png)

**If not:** "Waiting" means nothing has come in yet. Check the distance and the
battery. More in [Bluetooth thermometers](USER-GUIDE-REFERENCE.md#bluetooth-thermometers).
A sensor that is not found or read well: [Add a device: send a
capture](ADD-A-DEVICE.md).

<a id="6-add-your-first-room-on-the-e32"></a>

### 6. Add your first room on the Hub

**Do**

1. Open **Rooms** and choose **Add room**. Type a name, for example "Living room".
2. Set the **State** to **On**. Choose the **Heating type**: radiators or
   floor heating.
3. Under **Temperature sources**, choose your thermometer.
4. Turn on **Use a week program**. Under **Start from a template**, choose
   **Workdays and weekend**.
5. Choose **Save rooms**.

**You see:** the room with its temperature, its target and the status
**Measured**. On the **Overview**, one line says why the room heats or not.

![The Hub Rooms page with a room, its week program, Smart warm-up and a reset time](img/screenshots/e32-rooms-144.png)

**If not:** no temperature? Go back to step 5. Does the page say **Managed in
Home Assistant**? Then set up the room in Home Assistant (step 10).

Floor heating without a mixing valve? It usually needs water of at most 45–50 °C.
Set that under **Settings → Heating and boiler → Smart warm-up and heating curve**, and save.
Leave **Lowest water temperature: automatic** on: the Hub then finds the lowest
water temperature itself and never goes below 30 °C. Turn it off only for a
lowest value of your own; the line under the fields says what the Hub
uses now.

### 7. Connect the Hub to the message broker

The Hub talks to Home Assistant through the broker. It needs its own login there.

**Do**

1. In Home Assistant, open **Settings → People → Users → Add user**. Name it
   `e32` and give it a password. (No **Users** tab? Turn on **Advanced mode** in
   your user profile.)
2. Open **Settings → System → Home Assistant**, part **MQTT broker**.
3. Tick **Connect to the MQTT broker**.
4. **Broker address**: the address of your Home Assistant, for example
   `192.168.1.10`. **Broker port**: `1883`.
5. **User name** and **Password**: the login from point 1.
6. Choose **Save settings** and let the Hub restart.

**You see:** after the restart, **Connect to the MQTT broker** is still ticked. Step 9 checks the link.

**If not:** step 9 tells you what is missing. Check the user name and password.

### 8. Install the Home Assistant integration

**Do**

1. Open **Settings → Marketplace** and choose **Add from link** at the top
   right.
2. Enter `https://github.com/dielessen/emthera-ha` and choose **Add**
   (type **Integration** if it asks).
3. Search for **Emthera**, open it and choose **Install**.
4. Restart Home Assistant: **Settings → System → Restart**.

**You see:** the Marketplace lists **Emthera** as installed.

**If not:** see [installing with the Marketplace](INSTALL.md#91-with-the-marketplace-recommended).
Home Assistant 2026.10 or older? There the same steps are done in **HACS**.

### 9. Connect Home Assistant to the Hub

**Do**

1. Open **Settings → Devices & services → Add integration**, choose **Emthera**.
2. In **Set up your heating installation**, type an **Installation name**, for
   example "Home". Tick **Show the Emthera dashboard**.
3. Choose **Add installation**.
4. Open Emthera and choose **Configure** (the gear icon). Choose **Hub
   connection**.
5. **Hub web address**: the address from step 1, with `http://`. **Hub
   password**: the password from step 2.
6. Choose **Submit**. Wait up to two minutes. The Hub may restart once.

**You see:** **Hub connected**. The Hub's **Overview** says **Home Assistant:
connected**. The sidebar now has the **Emthera** dashboard. Under
**Settings → Devices & services → Emthera** you find the device
**Emthera Hub**, your boiler (named after the model you choose in
**Choose and connect the boiler**, else **Boiler**) with its values and settings, one device per
room and per Bluetooth sensor, and **Thermostat on the boiler bus** when the Hub
hears another thermostat there.

From now on **Configure** has two items: **Open the settings page** (the way to
the dashboard's **Settings** tab) and **Hub connection**. Every setting is on the
dashboard's **Settings** tab. The name of the installation, the Hub's system log,
time zone and tester program, and the maintenance (restoring a backup, tidying
entity IDs, removing old Home Assistant rooms) are under **Settings →
Installation**. Without the Emthera dashboard, Configure keeps every setting
in its own item (**Rooms**, **House**, **Heating and boiler** …), with the same names.

![The Settings tab of the dashboard: seven entries, and the installation at a glance](img/screenshots/ha-dashboard-settings-144.png)

**If not:** the message says what is missing, mostly MQTT on the Hub (step 7).
More in [Connect Hub does not work](INSTALL.md#connect-hub-does-not-work).

### 10. Set up your rooms in Home Assistant

Your Hub rooms are already there. Here you add what Home Assistant knows.

**Do**

1. Open the **Emthera** dashboard, tab **Settings**, then **Rooms**. Each
   room is a card: the temperature now, the target, its state (**On**, **Heat along
   only**, **Off**) and what it does now. Choose the room, or **+ Room** for a new
   one. (From a room's card on the **Overview**: **Settings**, bottom right.)
2. The room's screen has a section for each part, each with one line of what is
   set; tap a section to open it. The panel remembers which sections you opened.
3. **General**: the name, **Heating** (**On**, **Heat along only** or **Off**, with
   the explanation of the chosen one under it), **Heating type**, and **Off until**
   while the room is Off ("Off until 14:00, then on again" on the list and the
   card). On a room that heats along, **Heat along up to** is here too, right under
   **Heating**: "The valve opens up to this temperature; the room asks for no heat
   itself." It is the same setting as the temperature without a week program. A
   heat-along room with a week program shows a sentence instead and the button
   **Use one fixed temperature**: it asks first, removes the week program and
   keeps the temperature you give.
4. **Temperature**: **Add a source** and search for a thermostat, a temperature
   sensor or your Bluetooth thermometer; the first one with a fresh value is used,
   **Use first** moves a source to the top. Optional: a **Setting device** you turn
   by hand (Home Assistant keeps it at the room's temperature; turning it changes
   the room). On an On room a radiator valve as setting device gets a hint: it
   regulates on its own sensor and often closes before the room is warm. A device
   is the setting device or a valve the Hub drives, not both. And the
   **Temperature without a week program**, with a line under it that says where
   the target comes from now ("Now 14 °C from the reset time of 22:00") and,
   after two weeks, the advice of how far the room heats along for free, with the
   button **Use** to take it over.
5. **Week program**: the week planner itself, for this room, with its own **Save to
   Hub** button (step 11). A new room starts with the standard program; switch off
   **Start with the standard week program** if it needs none.
6. **Windows and doors**: choose the **Window contacts** and **Door contacts**. The
   room pauses after the house's time (2 minutes for a window, 5 for a door); choose
   **Own value** to give this room its own.
7. **Radiator valves**: the room's valves with how each is driven, their battery
   and last report. **Add a valve** (or **Add from the BLU Gateway**), choose a
   valve's model when it is not recognised, or remove one. **Valve control** on:
   the valves follow the room, and the Hub puts a valve back within a minute when
   someone turns it. A valve that reports no position (a Sonoff TRVZB or TRV
   Gen2) says "Driven by temperature; the position cannot be read": the Hub sets
   its temperature and the valve opens and closes itself, on purpose. A thermometer of the Hub
   that Home Assistant also lists offers **Use the Hub's sensor**. A valve of
   another brand, or one that shows no battery or "set to"? [Add a device: send a
   capture](ADD-A-DEVICE.md); the [device matrix](DEVICES.md) says what is
   verified.
8. **People**: who uses this room (empty: the room follows the house), and the
   temperature while they are away.
9. **Notifications for this room**: which messages, and **Who gets them**:
   **Everyone with a phone** or **Chosen people** (pick them as chips; nobody
   chosen means the messages show in Home Assistant only). And **Temperature limits** (the lowest and highest target of the room).
10. The bar at the bottom appears as soon as you change something: choose
    **Save**. Repeat for every room.

Without the dashboard, Configure's room form holds the same fields: **Configure →
Rooms → Edit or remove a room**.

**You see:** the list of rooms, with what was saved. In Configure, for example
"Week program: none; the room keeps 14 °C without a week program."

![A room on the Settings tab: its sections General, Temperature, Week program, Windows and doors, People, Notifications, Temperature limits and Learning](img/screenshots/ha-dashboard-settings-room-144.png)

**You see:** on the dashboard's **Overview** tab, a card for each room. It shows
the temperature and one line why the room heats or not. Every tab of the dashboard
uses the whole width of your screen: one column on a phone, up to four on a large
monitor.

![The Emthera dashboard: the house card, the rooms, today and the house](img/screenshots/ha-dashboard-144.png)

On the **Rooms** tab each room has one card:

- At the top the room's name and its **state**. Tap the state to choose **On**,
  **Heat along only** or **Off**.
- The **arc** shows the temperature now and a dot where you want it. Tap the arc
  for Home Assistant's thermostat. **Target** with **−** and **+** changes it by half
  a degree. A quiet line under it says when the room goes back to its program.
- The **presets** (**Program**, **Comfort**, **Eco**, **Night**, **Boost**) set
  the room to a level; every room has the same five. **Program** goes back to the
  week program. A room without a week program uses the room defaults of
  **Settings → House** for the levels, and the card says so under the presets.
- The **bar** is today from 0 to 24 hours in the colours of the levels. A
  hatched part is Smart warm-up heating early; the line over the bar says when.
- The **line** is the last 24 hours: the measured temperature (blue) and the
  target (orange).
- The **tiles** are the room's devices: thermometer, radiator valves, windows and
  doors, people. A valve's tile also says what the Hub found, for example "put
  back to 17 °C".
- **Week program** and **Settings** at the bottom open the room's own screen.

What the Hub learns per room is on the **Learning** tab, not here.

![The Rooms tab: a card per room with the state, the arc and target, the presets, the bar of today, the last 24 hours and the devices](img/screenshots/ha-dashboard-rooms-144.png)

**If not:** a room says "No measurement"? Choose another temperature source.
The setting device does not follow the program? Open the room's thermostat in
Home Assistant and look under **Attributes**: `setting_device_error` says what
went wrong. After three failed tries in a row, **Settings → System → Repairs**
says so too, with what to check.
Details: [a room with a Home Assistant thermostat](USER-GUIDE-REFERENCE.md#a-room-with-a-home-assistant-thermostat-and-a-bluetooth-fallback),
[the setting device](USER-GUIDE-REFERENCE.md#week-program-and-setting-device)
and [windows and doors](USER-GUIDE-REFERENCE.md#windows-and-doors).

### 11. Set the week program

A time in the week program means "warm at that time". The Hub starts early by itself.

**Do**

1. Open the **Emthera** dashboard, **Settings → Rooms**, the room, section
   **Week program**: the week planner of that room.
2. Set the temperatures of the three levels: **Comfort**, **Eco** and **Night**.
3. Paint the blocks of each day with these levels.
4. Use **Copy…** to copy a day to other days. **Undo** takes back a step.
5. Under the planner, choose the room's **Smart warm-up**: **As the house**, **On**
   or **Off**.
6. Choose **Save to Hub**. The program, the reset times and Smart warm-up of the
   room are saved together.

**You see:** **Saved on the Hub.** The room card shows the level now and the next
one. For example: "Comfort until 22:30, then Night 18.0 °C". A reset time shows
as a marker above its day: an arrow down at its time with its value.

![A room's week program on the Settings tab: the three levels, the day bars with the reset times as markers, the list of reset times and Smart warm-up](img/screenshots/ha-week-planner-141.png)

**If not:** the card says the program was changed elsewhere? Reload and make
your change again. More in
[week program and setting device](USER-GUIDE-REFERENCE.md#week-program-and-setting-device).

**All rooms in one planner (optional).** Since 1.4.1 the dashboard has no
**Week program** tab: each room's program is on its own screen. The planner is
still a card you can add by hand to a dashboard of your own (**Edit dashboard →
Add card → Manual**):

```yaml
type: custom:openthermostat-e32-week
entry_id: 0123456789abcdef0123456789abcdef
```

It shows every room, with a tab per room. Replace the `entry_id` by your
installation's: in **Settings → Devices & services → Emthera**, open the
installation's devices; the address bar then ends with `config_entry=` and that
ID.

#### Set a room back at a fixed time

A **reset time** is a moment on chosen days. On that moment any manual change
ends and the room takes this value; the Hub does not work towards it. The value
is a temperature, or **On**, **Heat along only** or **Off**. After it, the room is
free again: a turn of its thermostat counts as always.

For example:

- A child's room that the child sets on the wall: every day at 22:00 back to
  14 °C. It never stays warm all night.
- Bathroom and hallway: every day at 23:00 back to Heat along only, also when
  someone made them warmer during the day.
- A bathroom with a program that warms it to 21 °C at 06:30 (warm on time): at
  08:00 back to Heat along only.

**Do, in Home Assistant**

1. Open the room's week planner: **Settings → Rooms**, the room, **Week program**.
2. Choose **+ Reset time**. A marker appears on the day you last touched, at 22:00,
   and its card opens. Set the time, tap the days it holds (or **Every day**,
   **Workdays**), and choose the value: **Temperature** (then − and + in half
   degrees) or **On**, **Heat along only** or **Off**. Choose **Done**. At most
   four.
3. To move one, drag its marker: it moves in steps of 15 minutes, on all its
   days. Tap a marker to change it or to **Remove** it.
4. Choose **Save to Hub**.

Under the planner the list **Reset times** shows the same reset times, each with
a button to change it and one to remove it: handy with a keyboard, a screen
reader or on a phone.

Or in Configure's room form (step 10): fill in **Reset times (optional)**, one per
line. The days as in the week program (`mon-fri`, `sat-sun`,
`daily`), the time, then a temperature or `on`, `heat along` or `off`. For the
examples: `daily 22:00 14`, `daily 23:00 heat along`, `daily 08:00 heat along`.

**Do, on the Hub**

1. Open **Rooms**, then the room and its block **Reset times**.
2. Choose **Add reset time**. Set the time, the days and the value. A room has
   at most four.
3. Choose **Save rooms**.

**You see:** the week planner shows each one as a marker above its day (an arrow
at its time, with "14°", "on", "heat along" or "off"), the list under it names
them, and on the day itself the room's card on the Hub says "Resets at 22:00 to
14.0 °C".

**If not:** no such field or block? The Hub needs software 1.4 or newer. More in
[reset times](USER-GUIDE-REFERENCE.md#reset-times).

### 12. Set up away and holiday

When everyone is out, the rooms go cooler. A holiday keeps them cool until you return.

**Do**

1. Open **Settings → House** on the dashboard, then **Presence and away
   temperature**.
2. Choose **Who lives here**. Set the **Temperature when nobody is home**
   (15 °C at the start). Choose **Save**.
3. For a holiday: **Settings → House → House mode and holiday**, then **Plan a
   holiday** under **Planned holidays**.
4. Choose when it **Starts** and when it **Ends (back home)**. Choose **Save**.

Without the dashboard: **Configure → House → Presence and away temperature**, and
**Configure → House → House mode and holiday → Plan a holiday**; choose
**Submit**.

**You see:** on the **Overview** tab, the **House** card. **Home or away** says
**Automatic**. **Holiday** shows your next holiday.

**If not:** "The Hub clock is not set yet"? Wait a minute and try again. More in
[away](USER-GUIDE-REFERENCE.md#away-the-whole-house-and-single-rooms) and
[the holiday planner](USER-GUIDE-REFERENCE.md#holiday-planner).

#### Summer

In summer the house needs no heating. The house mode **Summer** keeps it off
until you switch it off; hot water stays on and a room below 8 °C still asks for heat.

**Do**

1. On the **Overview** tab, tap **Home or away** and choose **Summer**. (Or the
   house mode in **Settings → House → House mode and holiday**, or in
   **Configure → House → House mode and holiday**.)
2. When it gets colder, choose the mode you had before again. The banner at the
   top of the dashboard has a button for it.

**You see:** "Summer mode: the heating stays off until you switch this off; hot water stays on and a room below 8 °C still asks for heat." Each room says **Summer** and its thermostat
is off.

**If not:** no **Summer** in the list? The Hub needs software 1.4.1 or newer.
A thermostat that says "Summer mode is on: switch it off first." is not broken:
in summer no room heats. More in
[summer mode](USER-GUIDE-REFERENCE.md#summer-mode).

<a id="13-let-the-e32-learn"></a>

### 13. Let the Hub learn

There is nothing to set. **Smart warm-up** and **Weather compensation** are on.
You see the first results after step 14, once the Hub controls the boiler.

**What to expect**

1. **The first mornings:** the Hub guesses when to start. It says "(estimate)".
   A room can be warm a little early or late.
2. **Every morning** it checks whether the room was warm on time. It then starts
   a bit earlier or later, a little at a time: at most a quarter of an hour a
   morning, and not at all after a morning that was within 10 minutes. A room
   that is still short at its switch time keeps its warm water until it is warm.
   Floor heating is often still late: the warmth stored in the floor is hidden
   from the room sensor, so the same shortfall can need 10 minutes one morning
   and over an hour the next before the room starts to rise. A room counts as
   **learned** only when four of its last five usable mornings were within a
   quarter of an hour; that takes about a week, and again after an update to 1.4.6.
3. **After the first full day:** **Yesterday** shows how the day went.
4. **From the fifth day:** **Noticed** compares yesterday with your usual days.
5. **Over the first weeks:** Weather compensation learns your house. In mild
   weather this can take weeks.
6. It also sets the burner rest itself, at most one small step a day.
7. **Planning the heating:** the Hub keeps a model of each room and checks its
   predictions every day. About a week of good predictions makes it ready: Home
   Assistant tells you once, as a house message (when house messages are on).
   Choose **Let the Hub plan the heating** under **Today's plan** on the
   **Learning** tab (or on the Hub device) and confirm. Nothing changes until
   you confirm. If its predictions get worse, the Hub goes back to heating as
   before by itself and asks you again later.

**Optional, per room:** a room that need not be warm at its switch times (a
guest room, a hall) can start heating at them instead, which saves gas. Open
**Settings → Rooms** on the dashboard (or Configure's room form, step 10), choose the
room and set **Smart warm-up** to **Off**. **On** keeps that room warm on time even with Smart
warm-up off for the house; **As the house** (the standard choice) follows the
house. On the Hub: **Rooms**, the room, **Week program → Smart warm-up**. More in
[Warm on time](USER-GUIDE-REFERENCE.md#warm-on-time-smart-warm-up).

**Optional:** a weather forecast helps it plan ahead. On the Emthera
dashboard, open the tab **Settings → Energy and outdoor temperature** and choose a
weather entity under **Weather forecast** (a weather entity you chose as the
outdoor temperature is filled in already; without the dashboard: **Configure →
Energy and outdoor temperature**). The **Comfort style** (**Settings → Heating and
boiler → Smart warm-up and weather compensation**, or the same item under Configure
→ Heating and boiler without the dashboard) says
what the plan weighs: **Comfort first**, **Balanced** (the standard choice) or
**Save most**; each choice has its explanation right under it.

**You see:** the dashboard tab **Learning**. At the top is **What the Hub
knows**, for example "The Hub knows your house: 62 %". Under it is the learning
path: for each thing the Hub learns a label, green when it is learned, amber
with what it still needs when it is not ("Warm on time Bedroom · 2 more
mornings"). The number rises by itself. Under it, **Per room**, each room has
a card with four facts: how long one degree takes, how fast the room cools,
the coolest water that warms in time, and the free heat. **A fact the Hub has
not learned yet says what it still needs** ("2 more warm-ups"), never a
number. The card also shows when Smart warm-up starts, seven dots for the last
mornings (green: warm on time, from 20 minutes early up to and including 10 minutes late), how far the room model is, and the advice.
Further down: the water temperature chart and **Yesterday**. What the Hub
changed in its own settings is under **Diagnostics**, in **What the Hub changed
by itself**. With a plan, **Today's plan** shows what the Hub plans,
why, when the room should be warm, and how the last morning went ("This
morning: 6 minutes early."). On the Hub:
**Learning → The Hub knows your house**, and on that same page the panel **The
heating plan** with the same sentence, the button to confirm once it is ready,
and the **Comfort style** choice.

![The Learning tab: what the Hub knows, the water temperature chart and yesterday](img/screenshots/ha-dashboard-learning-144.png)

Under the water temperature chart the boiler's own figures say from which
water it **burns steadily**: cooler water would make your boiler switch
off and on, so the Hub asks more. Once a day the Hub tries 2 °C cooler
water for half an hour and keeps it when the boiler still burns steadily;
**House and boiler** says what it tried (Hub: **Learning**).

**Changed your heating? Learn again.** After a rebuild (new radiators, a new
boiler, floor heating added, a room that is used differently) what the Hub
learned may no longer be true. Choose **Learn again** and it forgets that and
learns it again by itself. It asks first, and it only touches what it learned:
your week programs and settings stay. On the Hub, for one room: **Rooms**, the
room, block **Learning**. For the house: **Learning → Learn again**. In Home Assistant: the room's screen under **Settings → Rooms** (block
**Learning**), **Settings → Heating and boiler** (**Learn again: house**) and a
button at the foot of the room's card on the **Learning** tab. A Hub older than
1.4.4 does not offer it.

- **For a room** it clears the warm-up and the cooling, warm on time, the room's
  model and the free heat.
- **For the house** it clears the weather compensation, how your boiler responds
  (its highest and lowest water temperature), the water temperature at which it
  burns steadily, and the settings the Hub set itself.
- **What stays:** the week programs, every setting you made, the days already
  recorded (yesterday, the heating hours, hot water) and the boiler's lowest
  flame.

Until it has learned a fact again, the Hub uses its start values, and the
tile says what it still needs ("6 more warm-ups"). Use **Learn again** only
after a real change: a quiet week is not a reason.

**If not:** a tile that says what it still needs is normal in the first weeks. **House and boiler**
fills in only after step 14. More in
[learning](USER-GUIDE-REFERENCE.md#learning-how-the-hub-tunes-itself).

### 14. Let the Hub control the boiler

This is the switch-over. Only after it does the Hub heat your home.
Do it while you are at home, near the boiler. It takes about 30 minutes.

Does the Hub hear your old thermostat? Then it first runs a **trial run**. It
works out what it would do, but sends nothing. **Boiler test and takeover** then shows
**Ready for the Hub to control the boiler?**. Wait until all its lines
are green. Take over in the installation; the boiler test comes after it.

**Do**

1. Open **Settings → Heating and boiler → Boiler test and takeover**.
   Before the takeover it says: "The Hub does not control your boiler yet. The
   takeover comes first: let the Hub take over in the installation. Then this
   test can run as an extra check." Choose **Go to the takeover**. On a Hub you
   confirm the takeover only in the installation; in Home Assistant also with
   **Fix**.
2. **No other thermostat on the boiler.** Have an old thermostat? Switch the
   boiler off, disconnect the thermostat, switch the boiler on.
3. **Confirm the takeover.** Confirm that the Hub may control the boiler.

Then the test can run as an extra check. Choose **Start the boiler test** (or
**Run the test anyway**, when the Hub controlled this boiler before).

4. **Start heating.** Wait. The burner starts within 10 minutes.
5. **Hot water while heating.** Open a hot tap for 3 minutes. No hot water from
   this boiler? Choose **My boiler makes no hot water: skip this step**.
6. **Stop heating.** Wait. The burner switches off and stays off for 5 minutes.

**You see:** "The Hub now controls your boiler." The week program carries on.
The **Overview** says **The Hub controls the boiler**.

**Then watch for two weeks:** are the rooms warm on time? Is the dashboard band
not red? Look at **Yesterday** each day.

**If not:** the page stops the test and says what to do. To go back, choose
**Give control back to my thermostat**. Then reconnect your old thermostat.
Details: [the switch-over](USER-GUIDE-REFERENCE.md#the-attended-switch-over) and
the switch-over procedure.

### 15. Keep it up to date

Update while someone is at home. Read the release notes first (Home Assistant
shows them with each update).

**Do**

1. First the integration. Open **Settings → Updates**. Choose **Emthera**,
   then **Install**. Restart Home Assistant.
2. Then the software. In **Settings → Updates**, choose the Hub's **Software**,
   then **Install**. Keep the Hub switched on. Without Home Assistant: download
   the software file from emthera.nl/firmware and upload it under
   **Settings → Installation → Update by hand**.
3. The takeover stays: about two minutes after its restart the Hub controls the
   boiler again, without a question. Only when the boiler or the way the Hub
   talks to it changed does a repair appear (**Settings → System → Repairs**,
   for example **Your confirmation is needed**). It says
   why: choose **Fix** and confirm.

**You see:** the new version on the **Software** entity, and no repair.

**If not:** while a repair asks you to confirm, the Hub only asks for heat for a room below 8 °C. A new
software that does not start goes back by itself
([automatic rollback](INSTALL.md#135-automatic-rollback)). Coming from an older
version? The [update chain](INSTALL.md#131-update-order) says what each release
changes.

### 16. Boiler settings (only if you want it)

This is a preview. The Hub can change a few boiler settings, such as the hot
water temperature. It is off until you allow it.

**Do**

1. Open the dashboard's **Settings → Heating and boiler → Boiler settings
   (preview)**. No such row? Your Hub software does not have it yet.
2. Read the warning under **Allow the Hub to change boiler settings** (the list
   under it shows the boiler's values now). Tick **I understand: I watch the
   boiler after a change** and choose **Allow**.
3. Choose a setting in the list, for example **Selected hot water temperature**.
4. Choose the new value and **Change**. Switching heating or hot water off asks
   **Really switch it off?** first.
5. A setting marked **Verified on this boiler** is changed at once: the screen
   says **Saved**. Any other one opens **Watch your boiler**: watch it for up to
   15 minutes. Does it do what you expect?
6. Choose **Keep the new value** or **Put it back**.

**You see:** a line says "Kept: … stays at …" or "Put back: … is … again".
Choose **Done (the Hub puts it back after 15 minutes)** or do nothing, and the Hub
puts the old value back after 15 minutes. The card **The change you are watching
now** brings the dialog back.

![Settings → Heating and boiler → Boiler settings (preview): the settings with their state, Advanced (installer settings) and Stop the Hub changing boiler settings](img/screenshots/ha-dashboard-settings-boiler-141.png)

![The Watch your boiler step after a change](img/screenshots/ha-dashboard-settings-boiler-watch-141.png)

**If not:**

- The screen says **blocked** and shows **Check the boiler**? Check that setting
  on the boiler itself. Then choose **Boiler checked** (or **Fix** in the repair
  **Check the boiler: a setting could not be put back**).
- The message **Boiler setting put back**? Nobody kept the new value within
  15 minutes, or the boiler reported another value. Change it again if you
  want it.
- "The Hub changes at most 12 boiler settings a day"? Try again tomorrow.
- "The Hub is about to restart or update"? Try again in a minute. While the Hub
  heats with the boiler, a change works as usual.
- An EMS+ boiler? Its settings cannot be changed. After you switch it on, the
  page says: "The boiler is busy with a test, a reading or an update. Try again
  later." That stays so on an EMS+ boiler. Boiler settings can be changed on an
  EMS Classic boiler, and on an OpenTherm boiler only as far as the boiler
  allows; the page can say: "This boiler lets the Hub change no settings. The
  Hub only reads."

The installer settings are under **Advanced (installer settings)**: it asks
first and stays open for 30 minutes ("Advanced open, 25 min left"; **Close**
closes it sooner).

To stop, choose **Stop the Hub changing boiler settings** at the bottom of the
screen and confirm. **Boiler settings** on the Hub has the same. More in [boiler settings](USER-GUIDE-REFERENCE.md#boiler-settings-preview).

## Optional: Shelly devices for the floor pump and valves

Only for an E32 V2 with software 1.1 or newer, and only if you have them:

- a **Shelly Plug S Gen3** on the floor pump,
- **The Pill** with temperature probes on the floor pipes,
- a **Shelly BLU Gateway Gen3** with **Shelly BLU TRV** valves.

The Hub talks to them itself, over your home network. Home Assistant and the
message broker are not needed for it. Take these steps in order, and take
your time: each one first watches before anything is switched.

### 17. Add your Shelly devices

First set up each device in the **Shelly app**:

- your Wi-Fi, a password, the software up to date and the **cloud off**;
- a fixed address in your router (a **DHCP reservation**), so the Hub always
  finds it;
- for the valves: pair **every** valve with the BLU Gateway in the Shelly app.
  Give each one the name of its room there; the Hub shows that name.

Leave the floor pump running as it does now.

**Do**

1. Open **Settings → Devices** and choose **Add a device**. (In Home
   Assistant the same is on the dashboard tab **Settings → Devices → Shelly
   devices**: choose **Shelly device** (the screen is called **Add a Shelly
   device**), type the address, **What does it do?**, a name and the **Device
   password**, and choose **Save**; the Hub tests the address when you save.
   Without the dashboard: **Configure → Hub devices → Shelly devices**.)
2. Under **Add a device**, type the device's **IP address**. Choose
   **Test connection**.
3. Choose **What does it do?**, type a **Name** and the **Device password**.
   Choose **Add device**. Repeat for each device.
4. The Pill: give each probe its pipe, for example **Water to the floor (after
   the mixing valve)** and **Water back from the floor**. Choose **Save probe
   roles**.
5. The BLU Gateway: choose **Look for valves at the gateway** (on the Hub page; in
   Home Assistant open the gateway's own screen under **Devices → Shelly
   devices**). The Hub asks the gateway, and the list shows the valves it has
   paired, with their names. **Tap a valve to add it**; a valve already in the
   list says **Already in the list**. (Or choose **Add a valve** and type the
   **Valve number**, usually 200, 201 and so on.)
6. Wait a day. The Hub only reads; it switches nothing yet.

**You see:** every device with **Connected** and "last heard … ago". The Plug
shows its power. The Pill shows its temperatures, beside the boiler's water.
The gateway lists its valves with target, opening, battery and signal.

**If not:** **Not reachable since …**? Check the address and that the device
has power. **The password is not accepted**? Type it again under **Change or
remove**. A valve **Not paired with the gateway**? Pair it in the Shelly app.
**The gateway gave no list of its valves**? Update the gateway's software in
the Shelly app, or add the valves by number. A weak signal? Move the gateway
closer to the valves.

### 18. Set up the floor manifold, then let the Hub switch the pump

A manifold is saved as **Not yet mounted**: the Hub does not switch its plug and
does not use the probe's reading. You check that every part answers before the
Hub switches anything.

**Do**

1. Try the pump by hand once, before the manifold exists. Open **Settings → Devices** and tap the Plug. Under **Switch the pump by hand**,
   choose **On**, then **Off**. The power follows. Then **Automatic**.
2. Open **Settings → Heating and boiler → Manifold**. Choose **Add manifold**. (It needs a room with
   floor heating on no manifold yet: choose **Floor heating** at the
   room first.)
3. Tick the floor rooms under **Rooms on this manifold**. Choose the **Valve on
   the manifold**, the **Probe in the manifold** and the **Plug of the pump**.
   Check **Highest temperature in the manifold (°C)**: 30 to 50, usually 50 °C. Choose **Save**.
4. Watch for two days. Each part says what it reports (**Reports**,
   **Measures … now**, **Connected**), and the manifold says **Not yet
   mounted.** Does that match your floor?
5. Do all parts answer (**All parts answer.**), and does the Hub control your
   boiler (step 14)? Then choose **Everything is mounted: switch on**. With
   Shelly valves, do step 19 first.

**You see:** each part with what it reports, and **All parts answer.** After
step 5: **In use.** and **The manifold is in use. The Hub switches the pump.**
On **Settings → Devices**, the Plug says **Switches the pump of manifold …** and
shows its power.

**Good to know:** what the plug does when the Hub drops out depends on the
manifold. A manifold made on **Settings → Heating and boiler → Manifold** says: "If the Hub drops out,
the pump goes off within half an hour and the floor stays cold until the Hub is
back." Its plug under **Settings → Devices** says the same ("... the plug
switches the pump off within half an hour"). A floor circuit from before that
choice, where the Hub switches the pump, says there: "If the
Hub drops out, the plug switches the pump back on by itself within half an
hour." If the Hub does not switch the pump of a circuit, the page has no such
line. Until you switch a manifold on, its plug also switches the pump
on within half an hour and leaves it on. A manual **On** lasts the
time you choose. A maximum thermostat at the pump remains advisable.

**If not:** no button **Everything is mounted: switch on**? A line under the
manifold says why: a part that does not report yet (**The valve does not report
yet**, **The probe does not report yet**, **The plug does not report yet**), or
**The Hub does not control the boiler yet. The manifold can be switched on once
it does.** Choose **Let the Hub take over the boiler** (step 14).
Valve, probe or plug not listed? Pair it first under **Settings → Devices** (**Add a device**).

### 19. Add Shelly radiator and floor loop valves

Each valve gets a room and a role. A **radiator valve** gets the room's target
from the Hub and opens and closes to reach it. A **floor loop valve** on the
floor manifold is opened and closed by the Hub.

**Do**

1. Open **Rooms**, then the room. Under **Radiator valves**, choose **Add Shelly
   valve**.
2. Pick the valve. Choose **Radiator valve** or **Floor loop valve**.
3. For one radiator, for example the bathroom, tick **Keep this radiator open as
   the water's path**. Keep it until you know your boiler has a bypass.
4. Tick **Drive these valves from the Hub** and choose **Save valves**.
5. Start with one valve. Watch it for a day. Then add the others.

**You see:** each valve in the room with **Reporting**, its opening and
battery. The kept-open radiator says "held open as the water's path while the
boiler heats" when needed.

**If not:** **Gateway not reachable**? Check the gateway's USB power and Wi-Fi.
**Not found at the gateway**? Pair the valve again in the Shelly app, and check
its number on **Settings → Devices**. **Silent for 15 minutes**? Check the
valve's battery and its distance to the gateway.

More about Shelly devices, the pump rule and what happens when something is
away: [Shelly devices](USER-GUIDE-REFERENCE.md#shelly-devices-floor-pump-probes-and-valves).
The attended checks: Shelly acceptance.

<a id="does-the-e32-know-your-boiler"></a>

## Does the Hub know your boiler?

Under **Your boiler**, **Choose and connect the boiler** names the boiler found
on the bus.

**Do**

1. Open **Choose and connect the boiler**. Wait 10 minutes after the Hub starts.
2. Read **Your boiler**: the model, product number and version, and one
   sentence.

**You see:** one sentence. It starts with one of these words.

| The sentence starts with | The Hub shows |
| --- | --- |
| **Not recognised yet** | Not recognised yet: the Hub is waiting for the boiler to identify itself. |
| **This boiler model** | This boiler model has not been tested with Emthera yet. |
| **Not in the list yet** | Not in the list yet: share a recording so it can be listed. |
| **Not tested with Emthera yet** | Not tested with Emthera yet: share a recording so it can be tested. |
| **Tested by you** | Tested by you. On an EMS+ boiler: Tested by you: your result is not reviewed yet. |
| **Verified** | Verified: the Hub can control this boiler. |
| **A different boiler is connected** | A different boiler is connected than the one the Hub recognised before. |

Under the sentence the Hub says: "This is shown only: the Hub controls the
boiler as you chose it in the installation."

Under the sentence, **Why** gives the reason in a few words. Home Assistant
has the sensor **Boiler recognition** (on the boiler device) with the same five
state names.

**If not:**

- No model under **Your boiler**? Your Hub software does not have it.
- Still **Not recognised yet** after 30 minutes? Check the boiler cable, and
  that the boiler is on.
- **A different boiler is connected**? Did you replace the boiler? Choose **I
  changed the boiler**. Or, in Home Assistant, open the repair **A different
  boiler is connected** and choose **Fix**. Not replaced? Check the cable
  between the Hub and the boiler.

More in [boiler recognition](USER-GUIDE-REFERENCE.md#boiler-recognition).

## An EMS+ boiler: watch, test and share

On the Emthera Hub the boiler you choose in the installation decides how the
Hub controls it. What the Hub recognises of your EMS+ boiler (EMS 2.0) is only
shown. The Hub controls a boiler only after you took it over yourself
(step 14). An E32 V2 reads an EMS+ boiler and does not control it.

You can help: share a recording of your boiler's messages with the Emthera
project (the tester program), so this model can be tested. Do the steps below
in order. Each one is optional.

### A. Let the Hub watch your EMS+ boiler (trial run)

**Comparison with your thermostat (today)** says: "Watching only (optional): the
Hub works out what it would ask of the boiler, but sends nothing. Here you see
that next to what your thermostat really asked."

**Do**

1. Keep your thermostat connected. Do steps 1 to 13.
2. Open **Boiler test and takeover**. Find **Comparison with your thermostat (today)**.
3. Watch for a day. Let the heating run, and use hot water.

**You see:** the rows **Heating time Hub / thermostat** and **Burner starts Hub /
thermostat**. In Home Assistant: the **Comparison** view of the dashboard.

**If not:** "No comparison data yet", or **Without thermostat data** keeps
growing? Then the Hub does not hear what your thermostat asks. That is useful
to know: share it (step C).

### B. Does the boiler follow? (only if you want to help)

The card **Does the boiler follow?** says: "The Hub watches during ordinary
heating whether the boiler does what it asks. It only watches: it changes
nothing." It is the first block
of **All boiler data**. The block
**Test whether the boiler follows** on **Boiler test and takeover** says: "The takeover comes first: let the Hub take over in the installation. Then this test can run as an extra check." (step 14).

**Do**

1. Open **Diagnostics → All boiler data** and read **Does the boiler follow?**
2. Read the line under it. Before the takeover it says "The Hub does not
   control this boiler yet. After the takeover it watches whether the boiler
   follows." Once it asks for heat: "The Hub asks for heat and watches
   whether the boiler follows."
3. Read the rows: **Latest heat request**, **Sent by the Hub**, **Taken over by
   the boiler**, **Burner** and **Heat requests judged**. **What stops the Hub
   now** says why the Hub does not ask for heat, if it does not.
4. Do you want to help Emthera? Choose **Copy for Emthera** and paste the text
   in a message. Does your browser not allow copying? The text is shown,
   selected, to copy by hand.

**You see:** one of the sentences "The boiler follows: it took over the asked
water temperature and its burner started", "... and the water got warmer", or
"... The water was already warm enough, so the burner did not need to start."

**If not:** "The boiler did not take over the asked water temperature within …
minutes", "The boiler took over the asked water temperature, but its burner did
not start …", "The Hub could not send its request to the boiler" or "The boiler
stopped reporting while the Hub asked for heat". The card tells what happened;
it does not change anything. Share it with **Copy for Emthera**. While the
boiler makes hot water the card says "The boiler makes hot water now; the Hub
waits until it is done."

### C. Share your result

Nothing leaves your home by itself. You choose what to share.

**Do**

1. In Home Assistant, open the dashboard tab **Settings → Installation → Tester
   program**. Switch on **Take part in the tester program** and choose **Save**.
   (Without the dashboard: **Configure → Advanced and diagnostics → Tester
   program** only has the switch; the run is on the dashboard.)
2. Read the consent text and tick **I understand this and I take part**. Tick
   **Also include the 30-minute recording** if you agree (without it your report
   is incomplete). Choose **Yes, I take part**. With an OpenTherm boiler there is
   no such tick: the log of the boiler's values is always part of your report.
3. Follow the screen. It shows what the Hub has seen and the one thing that
   helps now (for example "open a hot water tap for two minutes"). Tap the three
   moment buttons when you do each thing, say what the boiler's display shows
   (never cause a fault for it) and add a photo of the type plate.
4. Choose **Finish**. Read what will be sent; **Show the whole file** opens it.
5. Choose **Save the file** and send it yourself as agreed, or **Open the public
   form** (everything you post there is public, the recording and the photo
   included). The saved files stay in Home Assistant for 7 days and open only
   while you are signed in.

**You see:** a saved file and one message that says whether it is complete. Nothing was sent.

**If not:** no run screen? Tick **Take part in the tester program** first. The recording is
not available? Your Hub has no room for it, or its software is older. Take part without it: the report is then incomplete.

Good to know: the files hold the boiler's messages, the product number and
the versions. They hold no passwords, network addresses or Wi-Fi names, and
no room names. The boiler's messages do hold room temperatures and the
thermostat's clock. More in
[the tester program](USER-GUIDE-REFERENCE.md#the-tester-program-and-the-path-to-verified).

The photos and the line are optional in the form, but the review needs them:
the type plate confirms the model, the display shows whether the Hub reads the
boiler's values correctly, and your line tells what the recording should show.
Forgot them? Add them to the issue later; you do not need to record again.

## The first days

After the takeover (step 14) the week program carries on and nothing needs
doing. This is what you see.

- **The first night.** The rooms follow their week program. In the morning
  the Hub starts heating early so the room is warm at your program time; in the
  first days that start is an estimate, so a room can be warm a little early or
  late. A room below 8 °C asks for heat.
- **The next morning.** On the **Learning** tab each room says how the morning
  went ("Yesterday warm at 06:34 (4 min late)") and **The Hub knows your
  house** shows a percentage that rises by itself. A tile that says what it
  still needs ("2 more warm-ups") is normal.
- **After the first full day,** **Yesterday** shows heating hours, burner
  starts and gas. From the fifth day **Noticed** compares yesterday with your
  usual days.
- **How you know it works:** the **Overview** says **The Hub controls the
  boiler**, the band of the house card is not red, and every room that asks for
  heat says why. Not what you expect? [Something is not right?](#something-is-not-right)
  lists what to check.

## Every day

**Warmer or cooler.** Turn the room's thermostat on the dashboard. That is a
manual change. With a week program it lasts until the next switch time, for
example 22:00, however long that is. Without a week program it becomes the
room's temperature without a week program, for good. A temperature never
changes the state of the room: an Off room stays Off. **Boost** heats for one
hour.

**On the Hub's Rooms page** the room card has **Temporarily different** with **Temperature**: type a
temperature and choose **Set**. A line says what it will do ("Until 22:00", or
"Becomes the temperature without a week program"). **Boost 1 hour** heats at once.
While a boost runs, the line under the field says what **Set** does to the
boost: choosing **Set** ends the boost and takes your temperature instead. **Stop boost** stands
beside it: it ends the boost, also for
a room without a week program, and the card says what the room does next
("Boost stopped: the room follows its week program again."). **Back to the week
program** ends a manual change early on a room with a week program. There is no
duration to choose.

**A room off.** Open **Settings → Rooms** on the dashboard and choose the room.
Set **Heating** to **Off**, and fill in **Off until (optional)** for a stop that
ends by itself. (In Configure's room form: **Off (no heat demand)**.)
Its thermostat, its card and its page on the **Rooms** tab still show the room's
temperature, for example "Off · 17.2 °C (Bluetooth sensor)" (software 1.4 or newer).

**A room that only heats along** (a hallway, a cellar). Set **Heating** to
**Heat along only**, or choose the preset **Heat along only** on the room's
thermostat. The room keeps its target and its radiator valves open for
it, but it never makes the boiler start. It warms while the boiler runs for the
other rooms. Its card says "Heats along". Below 8 °C it still asks for heat.
Switched off and on again, it heats along only again. A temperature you set on
its thermostat does not change that: the room stays on Heat along only and
the temperature becomes **Heat along up to** (or lasts until the next switch
time when the room has a week program). Choose another preset to change the state.

**A window or door open.** Nothing to do. The room pauses after 2 minutes for a
window, 5 for a door. It says "Paused: a window is open". Close it, and the room
heats again.

**Nobody home.** Nothing to do in **Automatic**. Leaving for longer? On the
**Overview**, tap **Home or away** and choose **Away**. Back home: **Automatic**.

**A holiday.** On the **Overview**, choose **Plan** under **Holiday**, or open
**Settings → House → House mode and holiday**. Then plan it as in step 12. The
house is warm again when you come back.

**Summer.** Tap **Home or away** on the **Overview** and choose **Summer**: the
heating stays off until you switch it off; hot water stays on and a room below 8 °C still asks for heat.
After five warm days the Hub asks you, as a house message, whether to switch it
on, and in summer after three cold days whether to switch it off. It never
switches by itself.

More: [temporary changes, windows and away](USER-GUIDE-REFERENCE.md#temporary-changes-open-windows-and-away).

## The status light

The Hub has a small light on its board. It is on from the first start; at night
it is dimmed (22:00 to 07:00). You can switch it off or on again at **Settings → System → Network → Advanced → Status light**: choose **Off** or **On** and **Save
settings**. The light changes at once.

| The light | What it means |
| --- | --- |
| White, three short flashes every 2 seconds | The Hub waits to be set up: the setup network is on, you have not yet set your own password, or the wizard is not finished yet. The light stops being white when you finish the wizard or choose "Finish later". |
| Blue, fast blink | An update is running. Leave the power on. |
| Green, steady | All works: the network, the MQTT broker and the boiler. |
| Orange, two flashes every 2 s | The Hub waits for you to confirm that it may control the boiler. |
| Red, slow blink (1 s on, 1 s off) | Something is wrong: the Hub has no network, has not heard the boiler for a minute, or Home Assistant has sent nothing for 15 minutes while a room measures only through it. |

If more than one is true, the light shows the first of these: an update (blue),
setting up (white), something wrong (red), waiting for your confirmation
(orange), and otherwise green.

## Notifications

A message on your phone when a room or the house needs you. Nothing is on until
you switch it on.

**Do**

1. Open the dashboard tab **Settings → Notifications**. The line at the top says
   where messages go now ("Messages go to Anna (Pixel 8). House messages go to
   nobody."). Two questions follow.
2. **Who gets messages**: tap a person. Choose their **Phone or app**: the
   Home Assistant app on their own phone stands chosen already as the suggestion;
   **Save** keeps it. Switch on **Also messages about the house** for the people
   who should get the house messages (off by default). The list then shows each
   person's phone and **Also house messages**.
3. **Which messages**: under **The house**, switch on **Notify about the house**
   and tick the **Problems** and the **Maintenance** messages you want; the grey
   line under each says what causes it. Choose **Save**.
4. Under **Rooms** on the same screen each room says what is on ("On: window
   open, too cold" or "Off"). Tap a room: its own screen opens at **Notifications
   for this room**; switch on **Notify about this room** and tick the messages you
   want.

![Settings → Notifications: the status line, then Who gets messages and Which messages](img/screenshots/ha-dashboard-settings-notifications-141.png)

Without the dashboard: **Configure → Notifications**, with the same parts
(**People and phones**, **The house**, **Rooms**).

![Configure → Notifications in Home Assistant without the dashboard: the menu with People and phones, The house and Rooms](img/screenshots/ha-dashboard-notifications-120.png)

**Who gets what.** Room messages go to the room's **Recipients**: you choose
them per room, on the room's screen under **Notifications for this room**. A
room you never chose for sends to everyone with a phone; an empty list sends to
nobody (the message shows in Home Assistant). After the update to 1.4.2 every
room keeps the people it had. The **People** of a room (step 10) only decide
whether the room follows the house or is away. House messages go only to the people with **Also messages about the house**
on. When nobody has it on, **The house** says so, and the messages show in Home
Assistant (the bell) instead; the same for someone with the tick but no phone
(the line at the top says "Anna (no phone: in Home Assistant)").

- **Window or door open** and **Room stays cold** (more than 1 °C below its
  target for over an hour): only to those who are home.
- **Temperature sensor silent** (30 minutes; another device of the room with a
  battery 24 hours: "probably empty") and **Battery low**: home or not. Every
  battery counts: a thermometer, a radiator valve, a window or door contact and
  the setting device. The message names the device, and comes once more after
  7 days if the battery stays low. The limit (20 % unless you change it) is
  under **Settings → Devices → Batteries**, where all batteries are listed.
- **The house, Problems:** a boiler fault, the Hub out of reach for 10 minutes
  (and a second message when it is back), the Hub waiting for your confirmation, a room below 8 °C and low water pressure. Day and night.
- **The house, Maintenance:** the boiler asking for maintenance (its H code,
  once per code), a new version of the Hub software or of this integration
  (once per version), the daily backup of the Hub settings that keeps
  failing (once, until a backup works again), the Hub ready to plan the
  heating (once each time it is ready for your confirmation), and the season
  hint (**Season: switch summer mode on or off?**): switch summer mode on after
  five warm days, or off when it gets colder (once per hint; on a phone with the
  Home Assistant app with the buttons **Switch summer mode on** or **off** and
  **Not now**). If your house messages were on before 1.4.1, the season hint is
  ticked for you once; untick it if you do not want it.

Each message comes once. The same message for a room comes at most once every
2 hours. Between 23:00 and 07:00 room messages wait for the morning, and come
only if the cause is still there. Someone without a phone sees the message in
Home Assistant (the bell) until the cause is gone. Automations get the event
`emthera_notification` with the same title and text. (Before the rename it was called
`open_thermostat_notification`; an installation that was moved still sends that one too, and the old action names
`open_thermostat.…` keep working, for the whole 1.x line.)

## Maintenance: put a backup back, tidy entity IDs, remove old rooms

Home Assistant keeps a backup of the Hub's settings every day. You rarely need
the rest, but it is all in one place: the dashboard tab **Settings →
Installation**, under **Maintenance**.

![Settings → Installation with Maintenance: Restore settings to this Hub open, then Tidy entity IDs and Remove old Home Assistant rooms](img/screenshots/ha-dashboard-settings-restore-141.png)

**Do**

1. **Put a backup back on this Hub**: open **Restore settings to this Hub**.
   Under **Backup**, choose one of the backups Home Assistant kept (newest
   first), or **Backup file** and **Choose a file…** for a backup file from the
   Hub's own page, with its **Passphrase of this backup** (leave it empty to
   restore without passwords and keys). **Another Hub (replacing a broken one)**
   is for a new Hub: type its address and password there.
   Choose **Check backup**: the screen says what the backup holds and what
   changes. Then choose **Restore**; one question (**Restore these settings?**)
   asks you to confirm, and the screen follows the Hub until it is back.
2. **Tidy entity IDs**: open **Tidy entity IDs** (optional). It says how many
   entities can get a shorter ID and how many of those your automations,
   scripts or dashboards use. Under **Which entities** choose **Only entities
   that are not used anywhere** (no automation, script or dashboard of yours uses them) or **All, I will update the
   places where they are used**, tick **I have read the list and want to rename
   these entities** and choose **Tidy**. Within the days the screen names you can
   open **Undo the entity ID tidy** and choose **Put the old IDs back**.
3. **Remove old Home Assistant rooms**: only shown while older rooms are left.
   Open it, read what happens and confirm (**Remove the old Home Assistant
   rooms?**).

**You see:** each step says what it did. A restore ends with the Hub running on the
backup's settings; the heating carries on.

**If not:** "The passphrase is not correct." Check it and try again; the Hub page
shows nothing more than that. "Check the backup again before you restore it." The
check is older than 30 minutes: choose **Check backup** again. More in
[backup and restore](USER-GUIDE-REFERENCE.md#backup-and-restore).

## Something is not right?

A problem turns the band at the top of the **Overview** red, with **Attention**.
Tap it to open **Settings → System → Repairs**. Each problem clears itself once
the cause is gone. Still stuck? See [troubleshooting](INSTALL.md#17-troubleshooting).

| What you see | What it means | What to do |
| --- | --- | --- |
| No measurement in a room | The room has had no temperature for 30 minutes. It no longer asks for heat itself and heats along while the boiler heats for a room that does measure. When no room measures at all, the Hub asks the boiler for no heat. | Check the sensor's battery and distance. Give at least one room, preferably the living room, a thermometer the Hub reads itself. |
| The Hub is not reporting | Home Assistant has not heard the Hub for 10 minutes. | Check the Hub's power and Wi-Fi. |
| The Hub sends no values | The Hub is online but sends no room and boiler values. | Restart: **Settings → System → Restart Hub**. |
| Home Assistant lost the Hub | Rooms get no new targets from Home Assistant. | Choose **Configure → Hub connection** again. |
| Your confirmation is needed | The Hub controlled your boiler, but something it was confirmed for changed (another boiler, another way to talk to it, a boiler it could not check, or software with new takeover rules). Since 1.4.6 an ordinary update keeps the takeover. It waits for you and only asks for heat for a room below 8 °C. | Choose **Fix** and confirm, or confirm the takeover again in the installation. |
| Waiting for your confirmation | The Hub waits until you confirm it may control the boiler. | Confirm the takeover in the installation: **Settings → Heating and boiler → Boiler test and takeover** has the button **Go to the takeover**. |
| Another thermostat is still active | Another thermostat still asks the boiler for heat. | Disconnect it from the boiler, then confirm the takeover again. |
| Boiler does not respond / Cannot reach the boiler | The Hub cannot get its request to the boiler. | Check the boiler cable, and that the boiler is on. |
| The Hub no longer knows how warm it is in the house | No temperature comes in any more from the rooms the Hub heats. If a room that is off is colder than 8 °C, the Hub keeps the boiler on a low setting and your rooms are not kept at the temperature you want. Otherwise it asks the boiler for no heat, and your house can cool down. When a temperature comes in again, heating continues by itself. | Look under Rooms for which thermometer sends nothing any more, and check its battery. |
| A room stays too cold | It has been too cold for 3 hours, despite heating. | Check the radiators get warm. Raise the highest water temperature. |
| Boiler water pressure low | The heating has too little water. | Top up to 1.5–2.0 bar, with the system cold. |
| Burner switches on and off too often | The Hub already lengthened the rest; it did not help. | Have your installer check the boiler's settings. |
| The Hub still uses the factory password | The Hub accepts no changes. | Choose **Fix** and set a new password. |
| The Hub has no free web session | Too many Hub pages are open. | Close Hub pages on other phones and computers. |
| The Hub uses another time zone | Week programs would switch at the wrong time. | Choose **Fix**. |
| Choose a new temperature source | A sensor was renamed or removed. | Choose **Fix** and pick another sensor. |
| A device seems to run its own schedule | Your thermostat or valve changes by itself. | Set the device to manual mode. |
| No recent backup of the Hub settings | No backup for 3 days. | Check the Hub is on and its password in Home Assistant. |
| The Hub does not receive the room values | The Hub runs on its own sensors and programs. | If it stays, restart Home Assistant. |
| **Messages the Hub could not read: n, last: …** (software 1.4.4) | The Hub received device messages since it started that it could not read (too large, cut off, from no known device). Not a fault of your heating. | Note the topic and reason, then [send a capture](ADD-A-DEVICE.md) of that device. The same line is on the Hub under **Diagnostics → Diagnostics and system log**. |
| Radiator valve not reporting | The valve is silent for more than two hours. | Check its battery and the Zigbee connection. A low battery is a message and a line under Batteries, no longer a Repairs item. |
| **shortened** beside a room (Diagnostics, software 1.4.5) | The room has so many valves with long names that the Hub left some of their details out to send the room at all. | Nothing: the valves still work. A blank battery or a missing "set to" line on such a valve is the reason. |
| A radiator valve says **Message too large to read** (software 1.4.4) | The Hub cannot read the valve's Zigbee2MQTT message: it is larger than 6 KB or cut off. The room counts the valve as not working. Since software 1.4.5 it says so after three unreadable messages in a row, within minutes. | Report it with the valve model and its size. Nothing needs to change on the valve. |
| Check the boiler: a setting could not be put back | A boiler setting may still have the new value. | Check it on the boiler, then choose **Fix**. |
| Boiler setting put back | Nobody kept a boiler setting within 15 minutes, or the boiler reported another value. | Nothing. Change it again if you want it. |
| The Hub asks an EMS+ boiler for nothing | The Hub heard another controller on the line in the last ten minutes. | Nothing: it passes by itself, without a restart. Did that controller ask for heat after you confirmed the takeover? Then the next row applies. |
| Another thermostat asked the boiler for heat (after you confirmed the takeover) | The takeover ends, for every boiler. The page says: "Another thermostat asked the boiler for heat." | Disconnect that thermostat from the boiler, then confirm the takeover again. A restart alone does not help. |
| The Hub stopped asking an EMS+ boiler for heat (another controller spoke while the Hub itself asked this boiler for heat) | The Hub stays off for this boiler until the next start. | Disconnect the other thermostat, restart the Hub, then confirm the takeover again. |
| The Hub stopped asking an EMS+ boiler for heat (the boiler twice in a row did not show the asked temperature) | The Hub stops with this boiler until the next start. The takeover stays. | Restart the Hub. |
| A different boiler is connected | The Hub shows: "A different boiler is connected than the one the Hub recognised before." | Replaced it? Choose **Fix**. If not, check the boiler cable. |
| Your boiler: Not in the list yet | The Hub shows: "Not in the list yet: share a recording so it can be listed." | Nothing. Want to help? Share a recording. |
| Your boiler: Not recognised yet, for 30 minutes | The boiler has not said which model it is. | Check the boiler cable, and that the boiler is on. |
| Your boiler: This boiler model has not been tested with Emthera yet | The Hub shows exactly that. | Nothing. Want to help? See [an EMS+ boiler](#an-ems-boiler-watch-test-and-share). |
| Why: Tested on this boiler, not yet reviewed | The Hub shows: "Tested by you: your result is not reviewed yet." | Share your result. |
| Why: The boiler speaks two protocols | The Hub hears both EMS Classic and EMS+ from the boiler. | Share your result. |
| Why: Does not stop cleanly when asked for no heat | The boiler does not stop cleanly when it is asked for no heat. | Share your result. |
| A Bluetooth sensor stays "Waiting" | The Hub received nothing from it. | Move it closer; check the battery. |
| The Hub page does not open | The Hub is off or not on your network. | See [the Hub is not reachable](INSTALL.md#the-hub-is-not-reachable). |
| A room is warm a little late | Normal in the first days. | Nothing: it learns every morning. |
| The Hub could not save what it learned | Its settings memory has too few free places beside what it keeps for its own settings. It keeps what it learned in memory and tries again 6 hours later or at the next day change. | Nothing now. If it lasts days, share its diagnostics (**Diagnostics → Diagnostics and system log**). |
| A Shelly device has a problem. | The Hub Overview line for any Shelly problem below. | Choose **Open the devices** (**Settings → Devices**, part **Shelly**): the device says what is wrong. |
| Not reachable since … / the pump's Plug does not answer | The Hub has not heard the device for 3 minutes. | Check its power, Wi-Fi and fixed address. Within half an hour of the last contact the plug acts by itself: a manifold made on **Settings → Heating and boiler → Manifold** switches its pump off; on an older floor circuit a pump the Hub switched off comes back on. |
| The pump takes no power | The Plug is on, but the pump draws almost nothing. | Have the pump's own switch bridged or set to its lowest. |
| The supply probe gives no reading / probe gives no reading | A probe on The Pill has given no reading for 5 minutes. | Check its cable at The Pill, and that it sits firmly on the pipe. |
| The BLU Gateway does not answer | The valves keep their last target. No new commands. | Check the gateway's USB power and Wi-Fi. |
| Radiator valve not found at the BLU Gateway | The gateway does not know the valve, or it is not paired. | Pair it again in the Shelly app, or remove it from the room. |
| Water too hot, pump off | The floor water was too hot for 2 minutes. | Check the mixing valve. The pump starts again by itself. |


## Want to know more?

The [reference](USER-GUIDE-REFERENCE.md) explains how everything works:
[where you set what](USER-GUIDE-REFERENCE.md#where-do-i-set-what),
[the dashboard](USER-GUIDE-REFERENCE.md#the-dashboard-in-home-assistant),
[learning](USER-GUIDE-REFERENCE.md#learning-how-the-hub-tunes-itself),
[energy, gas and warnings](USER-GUIDE-REFERENCE.md#energy-gas-and-warnings),
[radiator valves](USER-GUIDE-REFERENCE.md#radiator-valves),
[the trial run and the switch-over](USER-GUIDE-REFERENCE.md#the-trial-run-and-the-switch-over),
[backup and restore](USER-GUIDE-REFERENCE.md#backup-and-restore),
[replacing a broken Hub](USER-GUIDE-REFERENCE.md#replacing-a-broken-hub),
[logs](USER-GUIDE-REFERENCE.md#logs-and-the-diagnostics-console) and
[tidy entity IDs](USER-GUIDE-REFERENCE.md#tidy-entity-ids-optional).
