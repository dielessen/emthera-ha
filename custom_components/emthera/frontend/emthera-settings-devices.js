/* The section Devices of the settings panel (1.4.1, golf B; plan HA-INSTELPANEEL-FASE2.nl.md 3.4 and 7.2): one screen per
   block, built on kit v2. #devices lists the three blocks. Bluetooth sensors: the list with each sensor's reading,
   battery and rooms; a sensor's screen (its readings, its name, Remove sensor with a question); Pair a sensor (the E32
   searches, you choose what it heard, give it a name, its type and, when it encrypts, its key). Shelly devices: the
   list; a device's screen (The Pill's probe roles, a BLU Gateway's valves and Look for valves at the gateway, Remove
   device with a question); Add a Shelly device (#devices/shelly-add) and Add a valve (#devices/valve-add) as in 1.4.
   On EMS: read-only.
   Backend settings_devices.py: every screen has its own address and model (1.4.2, plan 3.9): #devices (the three
   blocks), #devices/bluetooth, #devices/pair, #devices/pair/<address> (the form of a device the search heard),
   #devices/sensor/<address> (its own name, the room it measures for, Remove sensor), #devices/shelly,
   #devices/device/<id>, #devices/bus, #devices/shelly-add and #devices/valve-add; the core reads and saves each, so
   the browser's back button, a reload and a link work as on every other screen. The actions of CONTRACT-1.4.1 §3
   (scan, scan_result, pair, pill_roles, set_pill_roles, gateway_scan, gateway_scan_result). The Search: with E32
   1.4.2 (ble.discovery.v1) it is off only while a requested search is queued or running (live.discovery); older
   firmware keeps the panel's own 95 s. Polling as the backend asks: scan_result every 3 s, gateway_scan_result every
   2 s until the search really ends (at most about three minutes), both stopped at done or when the screen is left (the E32 has four web sessions). A
   bindkey and a device password go to the backend once and stay in no state, log or page. */
const TEXTS = {
 nl: {
  'Devices': 'Apparaten',
  'Back to {page}': 'Terug naar {page}',
  'Bluetooth sensors': 'Bluetooth-sensoren',
  'Shelly devices': 'Shelly-apparaten',
  'On EMS': 'Op EMS',
  '{n} paired': '{n} gekoppeld',
  '{n} of 8 paired': '{n} van 8 gekoppeld',
  'Choose your sensor.': 'Kies je sensor.',
  'Devices found': 'Gevonden apparaten',
  '{n} without a reading': '{n} zonder meting',
  'No sensors paired yet': 'Nog geen sensoren gekoppeld',
  'Needs newer Hub software': 'Vraagt om nieuwere Hub-software',
  '{gateway} with 1 valve': '{gateway} met 1 kraan',
  '{gateway} with {n} valves': '{gateway} met {n} kranen',
  'Choose on a sensor\'s screen which room it measures for.': 'Op het scherm van een sensor kies je voor welke ruimte hij meet.',
  'Pair a sensor': 'Sensor koppelen',
  'No Bluetooth sensors yet. Pair your first sensor.': 'Nog geen Bluetooth-sensoren. Koppel je eerste sensor.',
  'Measures for {rooms}': 'Meet voor {rooms}',
  'Not assigned to a room yet': 'Nog aan geen ruimte toegewezen',
  'Last reading {n} s ago': 'Laatste meting {n} s geleden',
  'Last reading {n} min ago': 'Laatste meting {n} min geleden',
  'Last reading {n} h ago': 'Laatste meting {n} uur geleden',
  'automatic': 'automatisch',
  'Without a name of its own, the sensor is named after the room that measures with it.': 'Zonder eigen naam heet de sensor naar de ruimte die ermee meet.',
  'Keep this name': 'Deze naam houden',
  'Measures for': 'Meet voor',
  'No room': 'Geen ruimte',
  'The room uses it as its first temperature source; other rooms stop using it.': 'De ruimte gebruikt hem als eerste temperatuurbron; andere ruimtes gebruiken hem dan niet meer.',
  'The entity IDs in Home Assistant still carry an older name.': 'De ID\'s van de entiteiten in Home Assistant dragen nog een oudere naam.',
  'Tidy entity IDs': 'ID\'s van entiteiten opruimen',
  'Saved: it measures for {room} now.': 'Opgeslagen: hij meet nu voor {room}.',
  'Saved: no room measures with it now.': 'Opgeslagen: geen ruimte meet er nu mee.',
  'Searching… (up to 90 s)': 'Zoeken… (tot 90 s)',
  '{room} already has {max} temperature sources. Remove one there first.': '{room} heeft al {max} temperatuurbronnen. Haal er daar eerst een weg.',
  '{room} measures only with this sensor. Give {room} another temperature source first.': '{room} meet alleen met deze sensor. Geef {room} eerst een andere temperatuurbron.',
  'The temperature sources of {room} cannot be changed like this. Change them on the room\'s screen.': 'De temperatuurbronnen van {room} kunnen zo niet worden gewijzigd. Wijzig ze op het scherm van de ruimte.',
  'The room could not be changed on the Hub. Nothing was changed.': 'De ruimte kon niet op de Hub worden gewijzigd. Er is niets gewijzigd.',
  'This room no longer exists. Choose another room.': 'Deze ruimte bestaat niet meer. Kies een andere ruimte.',
  'battery {value}': 'batterij {value}',
  'No reading': 'Geen meting',
  'Address {address}': 'Adres {address}',
  'Temperature': 'Temperatuur',
  'Humidity': 'Luchtvochtigheid',
  'Battery': 'Batterij',
  'Name': 'Naam',
  'Standard name': 'Standaardnaam',
  'At most 40 characters (fewer with special letters).': 'Hoogstens 40 tekens (minder met bijzondere letters).',
  'Remove sensor': 'Sensor verwijderen',
  'Remove': 'Verwijderen',
  'Remove {name}?': '{name} verwijderen?',
  'The Hub stops reading it and deletes its key, then restarts once, about 30 seconds later. To use it again, pair it again.': 'De Hub leest hem niet meer en wist zijn sleutel, en start daarna één keer opnieuw, ongeveer 30 seconden later. Om hem weer te gebruiken koppel je hem opnieuw.',
  'Rooms that measure with it: {rooms}.': 'Ruimtes die ermee meten: {rooms}.',
  'The Hub listens for about 30 seconds. Wake the sensor if needed.': 'De Hub luistert ongeveer 30 seconden. Maak de sensor zo nodig wakker.',
  'Search nearby': 'Zoek in de buurt',
  'Searching nearby…': 'Zoeken in de buurt…',
  'No devices found yet. Start a search and wake the sensor if needed.': 'Nog geen apparaten gevonden. Zoek opnieuw en maak de sensor zo nodig wakker.',
  'Unnamed Bluetooth device': 'Bluetooth-apparaat zonder naam',
  'Already added': 'Al toegevoegd',
  'Strong signal': 'Sterk signaal',
  'Fair signal': 'Redelijk signaal',
  'Weak signal': 'Zwak signaal',
  'More devices were received than this list can hold. Search again nearer to the device you want to add.': 'Er zijn meer apparaten ontvangen dan in deze lijst passen. Zoek opnieuw dichter bij het apparaat dat je wilt toevoegen.',
  'Sensor type': 'Sensortype',
  'Guessed from the device name: check it.': 'Geraden uit de apparaatnaam: controleer het.',
  'Thermometer with pvvx software (BTHome)': 'Thermometer met pvvx-software (BTHome)',
  'Encryption': 'Versleuteling',
  'Unencrypted': 'Onversleuteld',
  'BTHome v2 encrypted': 'BTHome v2 versleuteld',
  'MiBeacon v4/v5 encrypted': 'MiBeacon v4/v5 versleuteld',
  'Encryption key (bindkey)': 'Sleutel (bindkey)',
  'An encrypted sensor needs its 32-character key (bindkey). The Hub stores it and never shows it again.': 'Een versleutelde sensor heeft zijn sleutel van 32 tekens (bindkey) nodig. De Hub bewaart die en toont hem nooit meer.',
  'Pair': 'Koppelen',
  'Pairing…': 'Koppelen…',
  '{name} paired.': '{name} gekoppeld.',
  'The Hub talks to them itself over your home network, also without Home Assistant.': 'De Hub praat er zelf mee over je thuisnetwerk, ook zonder Home Assistant.',
  'Add a Shelly device': 'Shelly-apparaat toevoegen',
  'No Shelly devices yet.': 'Nog geen Shelly-apparaten.',
  'Zigbee devices': 'Zigbee-apparaten',
  'IP address': 'IP-adres',
  'Valve {id}': 'Kraan {id}',
  'Add valve': 'Kraan toevoegen',
  'A gateway takes at most 5 valves.': 'Een gateway neemt hoogstens 5 kranen.',
  'The devices the Hub hears on EMS. There is nothing to set here; their values are on the Hub under Diagnostics → All boiler data.': 'De apparaten die de Hub op EMS hoort. Hier is niets in te stellen; hun waarden staan op de Hub onder Diagnose → Alle ketelgegevens.',
  'The Hub has not reported them yet.': 'De Hub heeft ze nog niet gemeld.',
  'Nothing heard yet.': 'Nog niets gehoord.',
  'Device password': 'Wachtwoord van het apparaat',
  'The password you set in the Shelly app. It goes to the Hub only, which keeps a fingerprint of it; Home Assistant does not keep it. Leave it empty if the device has none.': 'Het wachtwoord dat je in de Shelly-app hebt ingesteld. Het gaat alleen naar de Hub, die er een vingerafdruk van bewaart; Home Assistant bewaart het niet. Laat het leeg als het apparaat er geen heeft.',
  'For example 192.168.1.40. When you save, the Hub asks the device who it is, which takes up to 16 seconds.': 'Bijvoorbeeld 192.168.1.40. Als je opslaat, vraagt de Hub het apparaat wie het is; dat duurt tot 16 seconden.',
  'What does it do?': 'Wat doet het?',
  'As the device says': 'Zoals het apparaat zegt',
  'The Hub asks the device what it is when you save.': 'De Hub vraagt het apparaat wat het is als je opslaat.',
  'The name the Hub and Home Assistant show. Leave it empty to use the standard name; the device\'s own name is offered on its row after you add it. At most 32 bytes (letters with accents count as two).': 'De naam die de Hub en Home Assistant tonen. Laat het leeg voor de standaardnaam; de eigen naam van het apparaat wordt na het toevoegen op zijn rij aangeboden. Hoogstens 32 bytes (letters met een accent tellen voor twee).',
  'There is no BLU Gateway in the list yet. Add one first.': 'Er staat nog geen BLU Gateway in de lijst. Voeg er eerst een toe.',
  'The gateway the valve is paired with.': 'De gateway waaraan de kraan gekoppeld is.',
  'Valve number': 'Kraannummer',
  'The number the gateway gave the valve, from 200 to 299.': 'Het nummer dat de gateway de kraan gaf, van 200 tot 299.',
  'Optional. Leave it empty to use the standard name; the Hub asks the gateway for the valve\'s own name and offers it on its row. At most 32 bytes (letters with accents count as two).':'Niet verplicht. Laat het leeg voor de standaardnaam; de Hub vraagt de gateway om de eigen naam van de kraan en biedt die aan op zijn rij. Hoogstens 32 bytes (letters met een accent tellen voor twee).',
  'Save the Bluetooth changes?': 'De Bluetooth-wijzigingen opslaan?',
  'The Hub saves these changes and restarts once, about 30 seconds later; the heating continues after about a minute.': 'De Hub slaat deze wijzigingen op en start één keer opnieuw, ongeveer 30 seconden later; de verwarming gaat na ongeveer een minuut verder.',
  'Save and let the Hub restart': 'Opslaan en de Hub opnieuw laten starten',
  'First set the device up in the Shelly app: your Wi-Fi, a password and the cloud off.': 'Stel het apparaat eerst in met de Shelly-app: je wifi, een wachtwoord en de cloud uit.',
  'Give it a fixed address in your router (a DHCP reservation), so the Hub always finds it.': 'Geef het een vast adres in je router (een DHCP-reservering), zodat de Hub het altijd vindt.',
  'Pair the valve with the gateway in the Shelly app first.': 'Koppel de kraan eerst in de Shelly-app aan de gateway.',
  'Then add it here by its number, from 200 to 299. Choose the valve\'s room under Rooms → the room → Set up this room → Valves.': 'Voeg hem dan hier toe met zijn nummer, van 200 tot 299. De ruimte van de kraan kies je onder Ruimtes → de ruimte → Ruimte instellen → Kranen.',
  '{name} added.': '{name} toegevoegd.',
  '{name} removed.': '{name} verwijderd.',
  'Valves removed: {count}.': 'Kranen verwijderd: {count}.',
  'Connect the Hub first: Configure → Hub connection.': 'Verbind eerst de Hub: Configureren → Hub-verbinding.',
  'This Hub\'s software does not support Shelly devices yet. Update the Hub (Settings → Updates → Emthera Hub Software), then try again.': 'De software van deze Hub ondersteunt Shelly-apparaten nog niet. Werk de Hub bij (Instellingen → Updates → Emthera Hub Software) en probeer het opnieuw.',
  'Use a name of 1 to 40 characters without line breaks.': 'Gebruik een naam van 1 tot 40 tekens zonder regeleinden.',
  'The Hub has no room left to store the sensors. Nothing was saved.': 'De Hub heeft geen ruimte meer om de sensoren op te slaan. Er is niets opgeslagen.',
  'The Hub refused the changes. Nothing was saved.': 'De Hub weigerde de wijzigingen. Er is niets opgeslagen.',
  'The Bluetooth sensors were changed on the Hub meanwhile. Nothing was saved; open Bluetooth sensors again.': 'De Bluetooth-sensoren zijn intussen op de Hub gewijzigd. Er is niets opgeslagen; open Bluetooth-sensoren opnieuw.',
  'Enter a Bluetooth address with six hexadecimal pairs.': 'Voer een Bluetooth-adres met zes hexadecimale paren in.',
  'This sensor is already paired with the Hub.': 'Deze sensor is al aan de Hub gekoppeld.',
  'You can add at most 8 Bluetooth devices.': 'Je kunt hoogstens 8 Bluetooth-apparaten toevoegen.',
  'Choose the sensor type: the Hub cannot tell it from the name.': 'Kies het sensortype: de Hub kan het niet uit de naam afleiden.',
  'This Bluetooth device profile is not supported.': 'Dit Bluetooth-apparaatprofiel wordt niet ondersteund.',
  'Select the encryption offered for this device profile.': 'Kies de versleuteling die bij dit apparaatprofiel hoort.',
  'This sensor sends encrypted readings: enter its 32-character key (bindkey).': 'Deze sensor versleutelt zijn metingen: vul zijn sleutel van 32 tekens (bindkey) in.',
  'Enter exactly 32 hexadecimal characters for the bindkey.': 'Voer precies 32 hexadecimale tekens voor de bindkey in.',
  'Unencrypted readings need no key: leave the bindkey empty or choose encrypted BTHome.': 'Onversleutelde metingen hebben geen sleutel nodig: laat de bindkey leeg of kies versleutelde BTHome.',
  'Search did not start. A scan may already be running, disabled, cooling down or unavailable.': 'Zoeken is niet gestart. Misschien loopt er al een zoekactie, staat zoeken uit of moet je even wachten.',
  'The Hub is updating the radio chip. Try again in a few minutes.': 'De Hub werkt de radiochip bij. Probeer het over een paar minuten opnieuw.',
  'Each probe role can be used once.': 'Elke sonderol kan één keer worden gebruikt.',
  'Choose a pipe from the list for each probe.': 'Kies voor elke sonde een leiding uit de lijst.',
  'A search runs at another gateway. Try again in a minute.': 'Er loopt al een zoekactie bij een andere gateway. Probeer het over een minuut opnieuw.',
  'Enter the address as four numbers, for example 192.168.1.40.': 'Vul het adres in als vier getallen, bijvoorbeeld 192.168.1.40.',
  'Another device in the list has this address.': 'Een ander apparaat in de lijst heeft dit adres.',
  'Nothing answers at this address. Check the address and that the device is on the same network.': 'Op dit adres antwoordt niets. Controleer het adres en of het apparaat op hetzelfde netwerk zit.',
  'The device did not answer in time. Try again.': 'Het apparaat antwoordde niet op tijd. Probeer het opnieuw.',
  'The device asks for a password before it says what it is. Check the address.': 'Het apparaat vraagt een wachtwoord voordat het zegt wat het is. Controleer het adres.',
  'This address does not answer like a Shelly device of the third generation.': 'Dit adres antwoordt niet als een Shelly-apparaat van de derde generatie.',
  'A test is already running. Try again in a moment.': 'Er loopt al een test. Probeer het zo opnieuw.',
  'This device is already in the list.': 'Dit apparaat staat al in de lijst.',
  'The Hub has no room for this device: it takes at most 6 Shelly devices. Remove a device or use shorter names.': 'De Hub heeft geen ruimte voor dit apparaat: hij neemt hoogstens 6 Shelly-apparaten. Verwijder een apparaat of gebruik kortere namen.',
  'The Hub has no room for more Shelly settings. Remove a device or use shorter names.': 'De Hub heeft geen ruimte voor meer Shelly-instellingen. Verwijder een apparaat of gebruik kortere namen.',
  'A manifold uses this valve. Change the manifold first on the dashboard: Settings → Heating and boiler → Manifold.': 'Een verdeler gebruikt deze kraan. Wijzig eerst de verdeler op het dashboard: Instellingen → Verwarming en ketel → Verdeler.',
  'A manifold uses this valve. Change the manifold first on the Hub: {place}.': 'Een verdeler gebruikt deze kraan. Wijzig eerst de verdeler op de Hub: {place}.',
  'The valve of the manifold stays on the Shelly gateway in this version.': 'De kraan van de verdeler blijft in deze versie via de Shelly-gateway lopen.',
  'A manifold uses this plug for its pump. Change the manifold first on the Hub: {place}.': 'Een verdeler gebruikt deze plug voor zijn pomp. Wijzig eerst de verdeler op de Hub: {place}.',
  'A manifold uses this probe. Change the manifold first on the Hub: {place}.': 'Een verdeler gebruikt deze sonde. Wijzig eerst de verdeler op de Hub: {place}.',
  'A manifold uses this plug for its pump. Change the manifold first on the dashboard: Settings → Heating and boiler → Manifold.': 'Een verdeler gebruikt deze plug voor zijn pomp. Wijzig eerst de verdeler op het dashboard: Instellingen → Verwarming en ketel → Verdeler.',
  'A manifold uses this probe. Change the manifold first on the dashboard: Settings → Heating and boiler → Manifold.': 'Een verdeler gebruikt deze sonde. Wijzig eerst de verdeler op het dashboard: Instellingen → Verwarming en ketel → Verdeler.',
  'Use a name of at most 32 bytes. Letters with accents count as two.': 'Gebruik een naam van hoogstens 32 bytes. Letters met een accent tellen voor twee.',
  'Use a password of up to 64 characters, without accents.': 'Gebruik een wachtwoord van hoogstens 64 tekens, zonder accenten.',
  'The device has a password: enter it, so the Hub can talk to it.': 'Het apparaat heeft een wachtwoord: vul het in, zodat de Hub ermee kan praten.',
  'A manifold or radiator group uses this plug for its pump. Take the pump out of it first{on_hub}.': 'Een verdeler of radiatorgroep gebruikt deze plug voor zijn pomp. Haal de pomp er eerst uit{on_hub}.',
  'A manifold or radiator group uses a probe of this device. Change it first{on_hub}.': 'Een verdeler of radiatorgroep gebruikt een sonde van dit apparaat. Pas die eerst aan{on_hub}.',
  'Use the valve\'s number, from 200 to 299.': 'Gebruik het nummer van de kraan, van 200 tot 299.',
  'This valve number is already in the list.': 'Dit kraannummer staat al in de lijst.',
  'Use a valve name of at most 32 bytes, without quotes or backslashes. A letter with an accent counts as two.': 'Gebruik een kraannaam van hoogstens 32 bytes, zonder aanhalingstekens of backslashes. Een letter met een accent telt voor twee.',
  'This valve is no longer in the list. Open the screen again.': 'Deze kraan staat niet meer in de lijst. Open het scherm opnieuw.',
  'The Hub refused this. Nothing was saved.': 'De Hub weigerde dit. Er is niets opgeslagen.',
  'The Hub could not be reached. Nothing was saved.': 'De Hub was niet bereikbaar. Er is niets opgeslagen.',
  'The Hub could not confirm that the settings were saved. Check them on the Hub before trying again.': 'De Hub kon niet bevestigen dat de instellingen zijn opgeslagen. Controleer ze op de Hub voordat je het opnieuw probeert.',
  'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.': 'De Hub heeft geen vrije websessie: sluit Hub-pagina\'s die je niet gebruikt, of wacht twee minuten, en probeer het opnieuw.',
  'The Hub is updating or restarting. Try again once its web page opens normally.': 'De Hub wordt bijgewerkt of start opnieuw. Probeer het opnieuw zodra zijn webpagina normaal opent.',
  'The Hub refused these settings. Nothing was saved.': 'De Hub weigerde deze instellingen. Er is niets opgeslagen.',
  'The Hub settings were changed meanwhile (on its web page?). Nothing was saved; try again.': 'De Hub-instellingen zijn intussen gewijzigd (op zijn webpagina?). Er is niets opgeslagen; probeer het opnieuw.',
  'This Hub software does not offer this setting. Update the Hub (Software update) first.': 'Deze Hub-software heeft deze instelling niet. Werk de Hub eerst bij (Software bijwerken).',
  'The Hub still uses its factory password and accepts no changes until you choose a new one: Settings → Repairs → “The Hub still uses the factory password”.': 'De Hub gebruikt nog het fabriekswachtwoord en accepteert geen wijzigingen tot je een nieuw kiest: Instellingen → Reparaties → “De Hub gebruikt nog het fabriekswachtwoord”.',
  'The Hub no longer accepts the saved password. Home Assistant asks for the new one: Settings → Devices & services → Emthera → Re-authenticate.': 'De Hub accepteert het bewaarde wachtwoord niet meer. Home Assistant vraagt om het nieuwe: Instellingen → Apparaten en diensten → Emthera → Opnieuw verifiëren.',
  'Plug of the pump': 'Plug van de pomp',
  'The Pill: temperature probes on the pipes': 'The Pill: temperatuursondes op de leidingen',
  'BLU Gateway: Shelly BLU TRV radiator valves': 'BLU Gateway: Shelly BLU TRV-radiatorkranen',
  'Boiler': 'Ketel',
  'Thermostat': 'Thermostaat',
  'EMS device': 'EMS-apparaat',
  'Saved on the Hub. It restarts in about 30 seconds to use the changes.': 'Opgeslagen op de Hub. Hij start over ongeveer 30 seconden opnieuw om de wijzigingen te gebruiken.',
  'Saved on the Hub. It restarts to use the changes as soon as an update or boiler test has finished.': 'Opgeslagen op de Hub. Hij start opnieuw om de wijzigingen te gebruiken zodra een update of keteltest klaar is.',
  'Nothing changed; the Hub was not written.': 'Er is niets gewijzigd; er is niets naar de Hub geschreven.',
  'Batteries': 'Batterijen',
  'Every device that reports a battery, the lowest first.': 'Elk apparaat dat een batterij meldt, de laagste bovenaan.',
  'No device reports a battery.': 'Geen apparaat meldt een batterij.',
  'Warn below': 'Waarschuwen onder',
  'Below this a battery counts as low: on this list, in the messages and on the dashboard.': 'Daaronder telt een batterij als laag: op deze lijst, in de meldingen en op het dashboard.',
  'The Hub keeps its own 20 % for the radiator valves it drives itself: at 20 % and below such a valve also shows Radiator valve problem.': 'De Hub houdt voor de radiatorkranen die hij zelf aanstuurt zijn eigen 20 % aan: op 20 % en lager toont zo’n kraan ook Probleem radiatorkraan.',
  '1 device': '1 apparaat',
  '{n} devices': '{n} apparaten',
  '{n} low': '{n} laag',
  'Low': 'Laag',
  'Fine': 'In orde',
  'No report': 'Geen melding',
  'Not in a room': 'In geen ruimte',
  'last reported {moment}': 'voor het laatst gemeld {moment}',
  'Bluetooth sensor': 'Bluetooth-sensor',
  'Radiator valve': 'Radiatorkraan',
  'Manifold valve': 'Kraan van de verdeler',
  'Window or door contact': 'Raam- of deurcontact',
  'Set with': 'Instellen met',
  'Temperature source': 'Temperatuurbron',
  'Choose 15, 20, 25 or 30 %.': 'Kies 15, 20, 25 of 30 %.'}};
const TITLES = {'shelly-add': 'Add a Shelly device', 'valve-add': 'Add valve', batteries: 'Batteries'};
const SUBTITLES = {'shelly-add': 'First set the device up in the Shelly app: your Wi-Fi, a password and the cloud off.',
 'valve-add': 'Pair the valve with the gateway in the Shelly app first.', batteries: 'Every device that reports a battery, the lowest first.'};
// The rest of each add form's explanation, behind "More".
const MORE = {'shelly-add': 'Give it a fixed address in your router (a DHCP reservation), so the Hub always finds it.',
 'valve-add': 'Then add it here by its number, from 200 to 299. Choose the valve\'s room under Rooms → the room → Set up this room → Valves.'};
// The block screens of #devices: [title, one sentence]; the screen above each in PARENTS.
const SCREENS = {
 bluetooth: ['Bluetooth sensors', 'Choose on a sensor\'s screen which room it measures for.'],
 pair: ['Pair a sensor', 'The Hub listens for about 30 seconds. Wake the sensor if needed.'],
 shelly: ['Shelly devices', 'The Hub talks to them itself over your home network, also without Home Assistant.'],
 zigbee: ['Zigbee devices'],
 bus: ['On EMS', 'The devices the Hub hears on EMS. There is nothing to set here; their values are on the Hub under Diagnostics → All boiler data.']};
const PARENTS = Object.freeze({bluetooth: 'list', pair: 'bluetooth', shelly: 'list', zigbee: 'list', bus: 'list', sensor: 'bluetooth', device: 'shelly', batteries: 'list'});
// The error codes of the save and of the actions (Configure's sentences; the actions' codes as glossary block "1.4.1 DEVICES-WS").
const ERRORS = {
 connect_e32: 'Connect the Hub first: Configure → Hub connection.',
 shelly_unsupported: 'This Hub\'s software does not support Shelly devices yet. Update the Hub (Settings → Updates → Emthera Hub Software), then try again.',
 ble_name_invalid: 'Use a name of 1 to 40 characters without line breaks.',
 ble_storage_full: 'The Hub has no room left to store the sensors. Nothing was saved.',
 ble_rejected: 'The Hub refused the changes. Nothing was saved.',
 ble_changed: 'The Bluetooth sensors were changed on the Hub meanwhile. Nothing was saved; open Bluetooth sensors again.',
 ble_address_invalid: 'Enter a Bluetooth address with six hexadecimal pairs.',
 ble_already_paired: 'This sensor is already paired with the Hub.',
 ble_full: 'You can add at most 8 Bluetooth devices.',
 ble_profile_needed: 'Choose the sensor type: the Hub cannot tell it from the name.',
 ble_profile_invalid: 'This Bluetooth device profile is not supported.',
 ble_encryption_invalid: 'Select the encryption offered for this device profile.',
 ble_key_needed: 'This sensor sends encrypted readings: enter its 32-character key (bindkey).',
 ble_key_invalid: 'Enter exactly 32 hexadecimal characters for the bindkey.',
 ble_key_not_used: 'Unencrypted readings need no key: leave the bindkey empty or choose encrypted BTHome.',
 ble_scan_not_started: 'Search did not start. A scan may already be running, disabled, cooling down or unavailable.',
 ble_radio_updating: 'The Hub is updating the radio chip. Try again in a few minutes.',
 // 1.4.2 (plan 3.9): "Measures for" on a sensor's screen (glossary block 1.4.2 HA-DEVICES).
 ble_room_full: '{room} already has {max} temperature sources. Remove one there first.',
 ble_room_only_source: '{room} measures only with this sensor. Give {room} another temperature source first.',
 ble_room_refused: 'The temperature sources of {room} cannot be changed like this. Change them on the room\'s screen.',
 ble_room_not_saved: 'The room could not be changed on the Hub. Nothing was changed.',
 ble_room_missing: 'This room no longer exists. Choose another room.',
 shelly_probe_role_duplicate: 'Each probe role can be used once.',
 shelly_probe_invalid: 'Choose a pipe from the list for each probe.',
 scan_busy: 'A search runs at another gateway. Try again in a minute.',
 shelly_ip_invalid: 'Enter the address as four numbers, for example 192.168.1.40.',
 shelly_ip_duplicate: 'Another device in the list has this address.',
 shelly_connect_failed: 'Nothing answers at this address. Check the address and that the device is on the same network.',
 shelly_timeout: 'The device did not answer in time. Try again.',
 shelly_auth_required: 'The device asks for a password before it says what it is. Check the address.',
 shelly_not_a_shelly: 'This address does not answer like a Shelly device of the third generation.',
 shelly_probe_busy: 'A test is already running. Try again in a moment.',
 shelly_duplicate_device: 'This device is already in the list.',
 shelly_full: 'The Hub has no room for this device: it takes at most 6 Shelly devices. Remove a device or use shorter names.',
 shelly_record_too_large: 'The Hub has no room for more Shelly settings. Remove a device or use shorter names.',
 manifold_valve_taken: 'A manifold uses this valve. Change the manifold first on the dashboard: Settings → Heating and boiler → Manifold.',
 // ronde 4 (V13): a Hub without the manifolds' form: the place on that Hub
 manifold_valve_taken_hub: 'A manifold uses this valve. Change the manifold first on the Hub: {place}.',
 manifold_valve_via_gateway: 'The valve of the manifold stays on the Shelly gateway in this version.',
 shelly_label_invalid: 'Use a name of at most 32 bytes. Letters with accents count as two.',
 shelly_password_invalid: 'Use a password of up to 64 characters, without accents.',
 shelly_password_needed: 'The device has a password: enter it, so the Hub can talk to it.',
 shelly_pump_in_use: 'A manifold or radiator group uses this plug for its pump. Take the pump out of it first{on_hub}.',
 shelly_probe_in_use: 'A manifold or radiator group uses a probe of this device. Change it first{on_hub}.',
 shelly_pump_in_manifold: 'A manifold uses this plug for its pump. Change the manifold first on the dashboard: Settings → Heating and boiler → Manifold.',
 shelly_probe_in_manifold: 'A manifold uses this probe. Change the manifold first on the dashboard: Settings → Heating and boiler → Manifold.',
 shelly_pump_in_manifold_hub: 'A manifold uses this plug for its pump. Change the manifold first on the Hub: {place}.',
 shelly_probe_in_manifold_hub: 'A manifold uses this probe. Change the manifold first on the Hub: {place}.',
 shelly_valve_invalid: 'Use the valve\'s number, from 200 to 299.',
 shelly_valve_duplicate: 'This valve number is already in the list.',
 shelly_valve_name_invalid: 'Use a valve name of at most 32 bytes, without quotes or backslashes. A letter with an accent counts as two.',
 shelly_valve_gone: 'This valve is no longer in the list. Open the screen again.',
 shelly_valves_full: 'A gateway takes at most 5 valves.',
 shelly_rejected: 'The Hub refused this. Nothing was saved.',
 e32_settings_unreachable: 'The Hub could not be reached. Nothing was saved.',
 e32_settings_unconfirmed: 'The Hub could not confirm that the settings were saved. Check them on the Hub before trying again.',
 e32_settings_no_free_session: 'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.',
 e32_settings_busy: 'The Hub is updating or restarting. Try again once its web page opens normally.',
 e32_settings_invalid: 'The Hub refused these settings. Nothing was saved.',
 e32_settings_changed: 'The Hub settings were changed meanwhile (on its web page?). Nothing was saved; try again.',
 e32_settings_update_required: 'This Hub software does not offer this setting. Update the Hub (Software update) first.',
 e32_settings_password_default: 'The Hub still uses its factory password and accepts no changes until you choose a new one: Settings → Repairs → “The Hub still uses the factory password”.',
 e32_password_changed: 'The Hub no longer accepts the saved password. Home Assistant asks for the new one: Settings → Devices & services → Emthera → Re-authenticate.',
 battery_limit_invalid: 'Choose 15, 20, 25 or 30 %.'};
// Product names and short type names stay as they are in every language.
const NAMES = {switch: 'Plug', probes: 'The Pill', gateway: 'BLU Gateway', pvvx_thermometer: 'pvvx', shelly_ht_display: 'Shelly H&T',
 xiaomi_monitor_3: 'Xiaomi', shelly_ht_full: 'Shelly BLU H&T Display', xiaomi_full: 'Xiaomi Monitor 3 (MJWSD05MMC)'};
// Configure's and the E32 page's words for a Shelly device and its state (e32_devices.WORDS).
const JOBS = {switch: 'Plug of the pump', probes: 'The Pill: temperature probes on the pipes', gateway: 'BLU Gateway: Shelly BLU TRV radiator valves'};
const ROLES = {boiler: 'Boiler', thermostat: 'Thermostat', device: 'EMS device'};
const DONE = {ble_saved: 'Saved on the Hub. It restarts in about 30 seconds to use the changes.',
 ble_saved_restart_later: 'Saved on the Hub. It restarts to use the changes as soon as an update or boiler test has finished.',
 ble_unchanged: 'Nothing changed; the Hub was not written.'};
// The three sensor types the panel pairs (a Shelly BLU TRV goes through the BLU Gateway) and the encryptions each takes, its own first.
const TYPES = Object.freeze({pvvx_thermometer: ['none', 'bthome_v2'], shelly_ht_display: ['bthome_v2', 'none'], xiaomi_monitor_3: ['mibeacon_v4_v5']});
const ENCRYPTIONS = {none: 'Unencrypted', bthome_v2: 'BTHome v2 encrypted', mibeacon_v4_v5: 'MiBeacon v4/v5 encrypted'};
// Polling (S-DEVICES-WS): the Bluetooth search every 3 s until done; the gateway every 2 s for at most a minute.
const POLL_BLE_MS = 3000, POLL_GATEWAY_MS = 2000, GATEWAY_MS = 180000, MAX_SENSORS = 8;
// Material Design Icons (Apache-2.0) the kit does not carry.
const ICON_PATHS = Object.freeze({
 pencil: 'M20.71,7.04C21.1,6.65 21.1,6 20.71,5.63L18.37,3.29C18,2.9 17.35,2.9 16.96,3.29L15.13,5.12L18.88,8.87M3,17.25V21H6.75L17.81,9.94L14.06,6.19L3,17.25Z',
 plug: 'M16,7V3H14V7H10V3H8V7H8C7,7 6,8 6,9V14.5L9.5,18V21H14.5V18L18,14.5V9C18,8 17,7 16,7Z',
 probe: 'M19.47 3.47L13.47 9.47L10.53 10C10.22 10.03 9.94 10.18 9.72 10.4L2.81 17.31C1.74 18.38 1.74 20.12 2.81 21.2C3.88 22.27 5.62 22.27 6.7 21.2L13.61 14.29C13.83 14.07 14 13.79 14.03 13.5L14.54 10.54L20.54 4.54L22 2L19.47 3.47M11 14.38C10.24 14.38 9.62 13.76 9.62 13S10.24 11.62 11 11.62 12.38 12.24 12.38 13C12.37 13.76 11.76 14.38 11 14.38Z',
 gateway: 'M20.2,5.9L21,5.1C19.6,3.7 17.8,3 16,3C14.2,3 12.4,3.7 11,5.1L11.8,5.9C13,4.8 14.5,4.2 16,4.2C17.5,4.2 19,4.8 20.2,5.9M19.3,6.7C18.4,5.8 17.2,5.3 16,5.3C14.8,5.3 13.6,5.8 12.7,6.7L13.5,7.5C14.2,6.8 15.1,6.5 16,6.5C16.9,6.5 17.8,6.8 18.5,7.5L19.3,6.7M19,13H17V9H15V13H5A2,2 0 0,0 3,15V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V15A2,2 0 0,0 19,13M8,18H6V16H8V18M11.5,18H9.5V16H11.5V18M15,18H13V16H15V18Z',
 wifi: 'M12,21L15.6,16.2C14.6,15.45 13.35,15 12,15C10.65,15 9.4,15.45 8.4,16.2L12,21M12,3C7.95,3 4.21,4.34 1.2,6.6L3,9C5.5,7.12 8.62,6 12,6C15.38,6 18.5,7.12 21,9L22.8,6.6C19.79,4.34 16.05,3 12,3M12,9C9.3,9 6.81,9.89 4.8,11.4L6.6,13.8C8.1,12.67 9.97,12 12,12C14.03,12 15.9,12.67 17.4,13.8L19.2,11.4C17.19,9.89 14.7,9 12,9Z',
 bus: 'M18,11H14.82C14.4,9.84 13.3,9 12,9C10.7,9 9.6,9.84 9.18,11H6C5.67,11 4,10.9 4,9V8C4,6.17 5.54,6 6,6H16.18C16.6,7.16 17.7,8 19,8A3,3 0 0,0 22,5A3,3 0 0,0 19,2C17.7,2 16.6,2.84 16.18,4H6C4.39,4 2,5.06 2,8V9C2,11.94 4.39,13 6,13H9.18C9.6,14.16 10.7,15 12,15C13.3,15 14.4,14.16 14.82,13H18C18.33,13 20,13.1 20,15V16C20,17.83 18.46,18 18,18H7.82C7.4,16.84 6.3,16 5,16A3,3 0 0,0 2,19A3,3 0 0,0 5,22C6.3,22 7.4,21.16 7.82,20H18C19.61,20 22,18.93 22,16V15C22,12.07 19.61,11 18,11M19,4A1,1 0 0,1 20,5A1,1 0 0,1 19,6A1,1 0 0,1 18,5A1,1 0 0,1 19,4M5,20A1,1 0 0,1 4,19A1,1 0 0,1 5,18A1,1 0 0,1 6,19A1,1 0 0,1 5,20Z',
 valve: 'M4 22H2V2H4M22 2H20V22H22M17.24 5.34L13.24 9.34A3 3 0 0 0 9.24 13.34L5.24 17.34L6.66 18.76L10.66 14.76A3 3 0 0 0 14.66 10.76L18.66 6.76Z',
 magnify: 'M9.5,3A6.5,6.5 0 0,1 16,9.5C16,11.11 15.41,12.59 14.44,13.73L14.71,14H15.5L20.5,19L19,20.5L14,15.5V14.71L13.73,14.44C12.59,15.41 11.11,16 9.5,16A6.5,6.5 0 0,1 3,9.5A6.5,6.5 0 0,1 9.5,3M9.5,5C7,5 5,7 5,9.5C5,12 7,14 9.5,14C12,14 14,12 14,9.5C14,7 12,5 9.5,5Z',
 trash: 'M9,3V4H4V6H5V19A2,2 0 0,0 7,21H17A2,2 0 0,0 19,19V6H20V4H15V3H9M7,6H17V19H7V6M9,8V17H11V8H9M13,8V17H15V8H13Z',
 signal3: 'M21,4H16V20H21V4M14,9H9V20H14V9M7,14H2V20H7V14Z',
 signal2: 'M19.5,5.5V18.5H17.5V5.5H19.5M21,4H16V20H21V4M14,9H9V20H14V9M7,14H2V20H7V14Z',
 signal1: 'M19.5,5.5V18.5H17.5V5.5H19.5M12.5,10.5V18.5H10.5V10.5H12.5M21,4H16V20H21V4M14,9H9V20H14V9M7,14H2V20H7V14Z',
 battery: 'M16,20H8V6H16M16.67,4H15V2H9V4H7.33A1.33,1.33 0 0,0 6,5.33V20.67C6,21.4 6.6,22 7.33,22H16.67A1.33,1.33 0 0,0 18,20.67V5.33C18,4.6 17.4,4 16.67,4Z'});
const BUS_ICON = Object.freeze({boiler: 'fire', thermostat: 'thermostat', device: 'devices'});

/* ---- helpers of this section (the kit is full: they live here) ---- */
const hex = address => String(address).match(/../g).join(':').toUpperCase();
// One name for a Shelly device or valve (SH-NAME-1): the owner's name, else the E32's own text for it (live 'name:<n>' = its
// `display`; its English standard text is translated by its parts), else only the kind. No screen makes up a name of its own.
const standardName = (display, t) => {
 const m = /^Valve (\d+)(?: · (.+))?$/.exec(display);
 return m ? t('Valve {id}', {id: m[1]}) + (m[2] ? ' · ' + standardName(m[2], t) : '') : display;
};
const deviceName = (d, live, t) => d.label || (live?.['name:' + d.n] ? standardName(live['name:' + d.n], t || (text => text)) : NAMES[d.kind]);
const valveName = (d, v, live, t) => v.name || (live?.['name:' + d.n + ':' + v.id] ? standardName(live['name:' + d.n + ':' + v.id], t) : t('Valve {id}', {id: v.id}));
const sleep = ms => new Promise(done => setTimeout(done, ms));
function icon(kit, name, size = 24) {
 if (kit.icons.includes(name)) return kit.icon(name, {size});
 const svg = kit.icon('info', {size});
 svg.setAttribute('data-icon', name);
 svg.firstChild.setAttribute('d', ICON_PATHS[name] || ICON_PATHS.wifi);
 return svg;
}
// A card whose head icon may be one of this section's.
function card(kit, {icon: name, ...o}, ...children) {
 const el = kit.card({...o, icon: kit.icons.includes(name) ? name : 'info'}, ...children);
 if (!kit.icons.includes(name)) el.querySelector('.ot-card-icon')?.replaceChildren(icon(kit, name));
 return el;
}
// A button with one of this section's icons (kit.button knows only the kit's).
function button(kit, text, onClick, kind, name, attrs = {}) {
 const el = kit.button('', onClick, kind, attrs);
 el.replaceChildren(...[name ? icon(kit, name, 20) : null, kit.h('span', {text})].filter(Boolean));
 return el;
}
// A list row in the core's row look, with status labels and a value on the right: a link (route), a button or static.
function item(kit, {name, label, lines = [], chips = [], value, route, onClick, disabled, data = {}, trailing, live}) {
 const {h} = kit, attrs = {class: 'row with-icon dv-row' + (disabled ? ' muted' : '') + (route || onClick ? '' : ' static')};
 for (const [k, v] of Object.entries(data)) attrs['data-' + k] = v;
 const el = route && !disabled ? h('a', {...attrs, href: route}) : onClick ? h('button', {...attrs, type: 'button', disabled}) : h('div', attrs);
 if (onClick && !disabled) el.addEventListener('click', e => { if (e.button || e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); onClick(e); });
 const text = h('span', {class: 'row-text'}, h('span', {class: 'row-label'}, label));
 for (const line of lines.filter(Boolean)) text.append(h('span', {class: 'row-line', text: kit.together(line)}));
 const tags = h('span', {class: 'dv-chips'});
 text.append(tags);
 const right = h('span', {class: 'dv-value'});
 const draw = hass => {
  const now = live ? live(hass) : {chips, value};
  tags.replaceChildren(...(now.chips || []).filter(Boolean).map(([t, tone, i]) => kit.chip(kit.together(t), tone, i)));
  tags.hidden = !tags.childElementCount;
  right.textContent = now.value ? kit.together(now.value) : '';
  right.hidden = !now.value;
 };
 if (live) { el.setAttribute('data-live', ''); el._live = draw; }
 draw(null);
 el.append(h('span', {class: 'row-icon'}, icon(kit, name)), text, right);
 if (trailing) el.append(trailing);
 else if ((route || onClick) && !disabled) el.append(h('span', {class: 'chevron'}, kit.icon('chevron-right', {size: 20})));
 return el;
}
// A reading of a Home Assistant sensor: {value, unit} or null.
function reading(hass, id) {
 const st = id && hass?.states?.[id], value = st && st.state !== '' ? Number(st.state) : NaN;
 return st && Number.isFinite(value) ? {value, unit: st.attributes?.unit_of_measurement || ''} : null;
}
const shown = (kit, r, lang, digits) => (r ? `${kit.number(r.value, lang, digits)} ${r.unit}`.trim() : '');
const signal = rssi => (typeof rssi !== 'number' ? null : rssi >= -70 ? ['Strong signal', 'signal3'] : rssi >= -85 ? ['Fair signal', 'signal2'] : ['Weak signal', 'signal1']);
const problem = tone => (tone ? 'attention' : 'rest');

/* ---- the screens of #devices, one address each (1.4.2): the core reads, saves and keeps the history ---- */
const state = {screen: 'list', root: null, ctx: null, item: null, flash: null, quiet: null, form: null, scan: null, pill: null, gateway: null,
 prefill: null, valveGateway: null, valveFrom: null, autostart: false, followed: null};
const SCREEN = /^(bluetooth|pair|shelly|zigbee|bus|batteries|sensor\/[0-9a-f]{12}|pair\/[0-9a-f]{12}|device\/[^/]+)$/;
const screenOf = item => (item && SCREEN.test(item) ? item : 'list');
const parentOf = screen => (screen.startsWith('pair/') ? 'pair' : PARENTS[screen.split('/')[0]] || 'list');
const routeTo = screen => (screen === 'list' ? '#devices' : '#devices/' + screen);
// Open a screen: one step in the browser's history (the core's), its model read for it.
function show(screen) { state.ctx?.navigate(routeTo(screen)); }
// The screen changed (a link, back, forward, a reload): what belonged to the one before goes.
function moveTo(screen) {
 if (screen === state.screen) return false;
 state.screen = screen; state.flash = state.flash?.model ? null : state.flash; state.quiet = null;
 // A bindkey never outlives its form; a device's screen reads its probes again.
 if (state.form && screen !== 'pair/' + state.form.address) state.form.bindkey = '';
 if (!screen.startsWith('device/')) state.pill = null;
 state.rename = null; state.details = null;
 return true;
}
const FOCUS = Object.freeze(['fk', 'found', 'foundValve', 'search', 'gatewayScan', 'saveRoles', 'pairSubmit', 'removeValve']);
function redraw(moved) {
 const {root, ctx} = state;
 if (!root?.isConnected || !ctx || screenOf(ctx.item) !== state.screen) return;
 // Focus stays where it was across a redraw (a field, a row the search found, a button), unless the screen moved.
 const a = root.getRootNode().activeElement, key = !moved && a && root.contains(a) ? FOCUS.find(k => a.dataset?.[k] != null) : null;
 const focus = key && `[data-${key.replace(/[A-Z]/g, c => '-' + c.toLowerCase())}="${CSS.escape(a.dataset[key])}"]`;
 root.replaceChildren(...drawScreen(ctx).filter(Boolean), ctx.kit.h('style', {text: STYLE + BATTERY_STYLE}));
 root.dataset.screen = state.screen.split('/')[0];
 if (focus) root.querySelector(focus)?.focus({preventScroll: true});
}
// A new screen: its title gets the focus (keyboard and screen reader users start there), the page scrolled up to it.
function focusTitle(root) {
 queueMicrotask(() => {
  if (!root.isConnected) return;
  const host = root.getRootNode().host;
  if (host && host.getBoundingClientRect().top < 0) host.scrollIntoView({block: 'start'});
  (root.querySelector('.dv-head .title') || root.closest('.page')?.querySelector('.title'))?.focus({preventScroll: true});
 });
}
// A screen's own head (the core's head stays for the list): back to the screen above, title, one sentence.
function head(ctx, title, subtitle) {
 const {kit, t} = ctx, {h} = kit, up = parentOf(state.screen);
 const label = up === 'list' ? t('Devices') : up === 'pair' ? t('Devices found') : t(SCREENS[up][0]);
 return h('header', {class: 'head dv-head'},
  h('a', {class: 'back', href: routeTo(up), 'data-dv-back': up, on: {click: e => { e.preventDefault(); show(up); }}},
   kit.icon('chevron-left', {size: 20}), h('span', {text: t('Back to {page}', {page: label})})),
  h('h2', {class: 'title', text: title, tabindex: '-1'}), subtitle ? h('p', {class: 'subtitle', text: subtitle}) : null);
}
// What the last save did (model.live.saved), on the screens it belongs to, until you move on.
function saved(ctx, kinds) {
 const {kit, t, model: m} = ctx, done = m.live?.saved;
 if (!done || !kinds.includes(done.done) || state.quiet === m) return null;
 const name = done.name || NAMES[done.kind] || '';
 // "Measures for" (1.4.2): the room it measures for now, then what the E32 does with a new name.
 const room = done.room === undefined ? '' : done.room ? t('Saved: it measures for {room} now.', {room: done.room}) : t('Saved: no room measures with it now.');
 const text = done.done === 'removed' ? t('{name} removed.', {name}) : done.done === 'valves_removed' ? t('Valves removed: {count}.', {count: done.count})
  : done.done === 'room_saved' ? room : [room, t(DONE[done.done])].filter(Boolean).join(' ');
 return kit.h('div', {class: 'dv-done', 'data-done': done.done}, kit.notice(text, 'success'));
}
// What was just added or paired, on the screen it went to, until you move on or save something else.
const flash = (ctx, kind) => {
 const f = state.flash;
 return f?.kind === kind && f.model === ctx.model ? ctx.kit.h('div', {class: 'dv-done', 'data-done': f.done}, ctx.kit.notice(f.text, 'success')) : null;
};
const toolbar = (kit, text, action) => kit.h('div', {class: 'dv-toolbar'}, kit.h('p', {class: 'help', text}), action);
const errorLine = (kit, text) => (text ? kit.inlineError(text) : null);

function drawScreen(ctx) {
 const s = state.screen;
 if (s === 'bluetooth') return bluetoothScreen(ctx);
 if (s === 'pair') return pairScreen(ctx);
 if (s.startsWith('pair/')) return pairForm(ctx, s.slice(5));
 if (s.startsWith('sensor/')) return sensorScreen(ctx, s.slice(7));
 if (s === 'shelly') return shellyScreen(ctx);
 if (s.startsWith('device/')) return deviceScreen(ctx, s.slice(7));
 if (s === 'zigbee') return zigbeeScreen(ctx);
 if (s === 'bus') return busScreen(ctx);
 if (s === 'batteries') return batteriesScreen(ctx);
 return listScreen(ctx);
}

/* ---- #devices: the three blocks ---- */
function bleFacts(ctx) {
 const m = ctx.model, live = m.live?.bluetooth || {};
 return (m.bluetooth || []).map(s => ({sensor: s, info: live[s.address] || {}, temperature: reading(ctx.hass, live[s.address]?.temperature)}));
}
// The room a sensor measures for (the rooms whose temperature sources list it), or that it has none yet.
const measuresLine = (t, info) => (info.rooms?.length ? t('Measures for {rooms}', {rooms: info.rooms.join(', ')}) : t('Not assigned to a room yet'));
// The age of the sensor's last reading, from its temperature entity (age_s, sent with every E32 message).
function lastReading(t, hass, id) {
 const age = hass?.states?.[id]?.attributes?.age_s;
 if (typeof age !== 'number' || age < 0) return null;
 return age < 60 ? t('Last reading {n} s ago', {n: Math.round(age)}) : age < 3600 ? t('Last reading {n} min ago', {n: Math.floor(age / 60)})
  : t('Last reading {n} h ago', {n: Math.floor(age / 3600)});
}
function listScreen(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit;
 const ble = m.bluetooth, sh = m.shelly, bus = m.live?.bus;
 const silent = ble ? bleFacts(ctx).filter(f => !f.temperature).length : 0;
 const bleLine = ble == null ? t('Needs newer Hub software') : !ble.length ? t('No sensors paired yet')
  : [t('{n} paired', {n: ble.length}), silent ? t('{n} without a reading', {n: silent}) : ''].filter(Boolean).join(' · ');
 const shellyLine = sh == null ? t('Needs newer Hub software') : !sh.devices.length ? t('No Shelly devices yet.')
  : sh.devices.map(d => (d.kind === 'gateway' ? ((d.valves || []).length === 1 ? t('{gateway} with 1 valve', {gateway: deviceName(d, m.live?.shelly, t)})
   : t('{gateway} with {n} valves', {gateway: deviceName(d, m.live?.shelly, t), n: (d.valves || []).length})) : deviceName(d, m.live?.shelly, t))).join(' · ');
 const busLine = bus == null ? t('The Hub has not reported them yet.') : !bus.length ? t('Nothing heard yet.')
  : bus.map(d => d.name || t(ROLES[d.role] || 'EMS device')).join(' · ');
 const go = screen => ({route: routeTo(screen), onClick: () => show(screen)});
 return [h('div', {class: 'card list dv-blocks'},
  item(kit, {name: 'bluetooth', label: t('Bluetooth sensors'), lines: [bleLine], data: {block: 'bluetooth'}, ...go('bluetooth')}),
  item(kit, {name: 'wifi', label: t('Shelly devices'), lines: [shellyLine], data: {block: 'shelly'}, ...go('shelly')}),
  // 1.4.14: only on a Hub with Zigbee.
  m.live?.zigbee ? item(kit, {name: 'devices', label: t('Zigbee devices'), lines: [zigbeeLine(ctx)], data: {block: 'zigbee'}, ...go('zigbee')}) : null,
  item(kit, {name: 'bus', label: t('On EMS'), lines: [busLine], data: {block: 'bus'}, ...go('bus')}),
  batteriesRow(ctx))];
}

/* ---- Bluetooth sensors ---- */
function bluetoothScreen(ctx) {
 const {kit, t, model: m, lang} = ctx, {h} = kit, out = [head(ctx, t('Bluetooth sensors'), t(SCREENS.bluetooth[1]))];
 out.push(flash(ctx, 'paired') || flash(ctx, 'ble') || saved(ctx, ['ble_saved', 'ble_saved_restart_later', 'ble_unchanged']));
 if (m.bluetooth == null) return [...out, kit.notice(t(ERRORS.e32_settings_update_required), 'info')];
 const full = m.bluetooth.length >= MAX_SENSORS;
 // Pair a sensor opens the search and starts it (a reload or a link to #devices/pair waits for you to search).
 const pair = button(kit, t('Pair a sensor'), () => { state.autostart = true; show('pair'); }, 'filled', 'plus', {disabled: ctx.readOnly || full, 'data-pair': ''});
 if (!m.bluetooth.length) return [...out, h('div', {class: 'ot-card'}, kit.empty({icon: 'bluetooth', text: t('No Bluetooth sensors yet. Pair your first sensor.'), action: pair}))];
 out.push(toolbar(kit, t('{n} of 8 paired', {n: m.bluetooth.length}), pair));
 if (full) out.push(h('p', {class: 'help dv-full', text: t('You can add at most 8 Bluetooth devices.')}));
 const list = h('div', {class: 'card list', 'data-list': 'sensors'});
 for (const f of bleFacts(ctx)) {
  const s = f.sensor, info = f.info, sig = signal(info.rssi);
  // Per sensor: its name (marked when it is automatic), the room it measures for, its reading, battery, signal and age.
  list.append(item(kit, {name: 'bluetooth', label: info.shown || s.name || hex(s.address), data: {sensor: s.address}, route: routeTo('sensor/' + s.address),
   onClick: () => show('sensor/' + s.address), lines: [measuresLine(t, info)],
   live: hass => {
    const temp = reading(hass || ctx.hass, info.temperature), battery = reading(hass || ctx.hass, info.battery), age = lastReading(t, hass || ctx.hass, info.temperature);
    return {value: temp ? shown(kit, temp, lang, 1) : '', chips: [info.automatic ? [t('automatic'), 'rest'] : null, !temp ? [t('No reading'), 'attention', 'alert'] : null,
     battery ? [t('battery {value}', {value: shown(kit, battery, lang, 0)}), problem(battery.value < (m.live?.battery_limit ?? 20))] : null, sig ? [t(sig[0]), 'rest'] : null,
     temp && age ? [age, 'rest'] : null]};
   }}));
 }
 out.push(list);
 return out;
}

// The question of a Bluetooth save: the E32 restarts once (Configure's words).
const restartQuestion = ctx => ({title: ctx.t('Save the Bluetooth changes?'),
 text: ctx.t('The Hub saves these changes and restarts once, about 30 seconds later; the heating continues after about a minute.'),
 confirm: ctx.t('Save and let the Hub restart')});
function sensorScreen(ctx, address) {
 const {kit, t, model: m, lang} = ctx, {h} = kit;
 if (m.missing) {  // a link to a sensor that was forgotten
  return [head(ctx, hex(address), t('Address {address}', {address: hex(address)})), kit.notice(t(ERRORS.ble_changed), 'info',
   kit.button(t('Bluetooth sensors'), () => show('bluetooth'), 'outlined', {'data-to-list': ''}))];
 }
 const info = m.live || {}, type = TYPES[m.profile] ? NAMES[m.profile] : m.profile, name = info.shown || m.own_name || hex(address);
 const out = [head(ctx, name, [type, t('Address {address}', {address: hex(address)})].join(' · '))];
 out.push(saved(ctx, ['ble_saved', 'ble_saved_restart_later', 'ble_unchanged', 'room_saved']));
 // The readings now, from the sensor's own Home Assistant entities (in Home Assistant's units).
 const values = h('div', {class: 'dv-readings', 'data-live': ''});
 values._live = hass => {
  const temp = reading(hass, info.temperature), hum = reading(hass, info.humidity), bat = reading(hass, info.battery);
  values.replaceChildren(kit.valueDisplay({value: temp ? kit.number(temp.value, lang, 1) : null, unit: temp?.unit, label: t('Temperature')}),
   ...(hum ? [kit.valueDisplay({value: kit.number(hum.value, lang, 0), unit: hum.unit, label: t('Humidity'), size: 'small'})] : []),
   ...(bat ? [kit.valueDisplay({value: kit.number(bat.value, lang, 0), unit: bat.unit, label: t('Battery'), size: 'small', tone: bat.value < (m.live?.battery_limit ?? 20) ? 'attention' : ''})] : []));
 };
 values._live(ctx.hass);
 const age = h('p', {class: 'help', 'data-live': ''});
 age._live = hass => { const text = lastReading(t, hass, info.temperature); age.textContent = text || ''; age.hidden = !text; };
 age._live(ctx.hass);
 out.push(h('div', {class: 'ot-card dv-sensor'}, values, h('p', {class: 'help', 'data-measures': '', text: measuresLine(t, info)}), age));
 // Its own name on the E32 (a sensor without one is named after its room: marked "automatic", kept with one tap) and
 // the room it measures for (that room's first temperature source; one plan write).
 const auto = info.automatic ? h('div', {class: 'dv-auto', 'data-automatic': ''}, kit.chip(t('automatic'), 'rest'),
  ctx.readOnly ? null : kit.button(t('Keep this name'), () => ctx.act({name}, restartQuestion(ctx)), 'text', {'data-keep-name': ''})) : null;
 out.push(h('div', {class: 'card form'}, h('div', {class: 'fields'},
  ctx.field('text', 'name', {label: t('Name'), maxlength: 40, help: t('Without a name of its own, the sensor is named after the room that measures with it.')}), auto,
  ctx.field('select', 'measures_for', {label: t('Measures for'), help: t('The room uses it as its first temperature source; other rooms stop using it.'),
   options: [{value: '', label: t('No room')}, ...(m.rooms || []).map(r => ({value: r.id, label: r.name}))]}))));
 // Its entities still carry an older name: Installation → Tidy entity IDs renames them (with a preview first).
 if (info.ids_stale && !ctx.readOnly) out.push(h('div', {'data-ids-stale': ''}, kit.notice(t('The entity IDs in Home Assistant still carry an older name.'), 'info',
  kit.button(t('Tidy entity IDs'), () => ctx.navigate('#installation'), 'outlined', {'data-tidy': ''}))));
 if (m.live?.more) out.push(sensorDetails(ctx, address));
 if (!ctx.readOnly) out.push(h('div', {class: 'dv-remove'}, button(kit, t('Remove sensor'), () => ctx.act({[`ble_forget:${address}`]: true}, {
  title: t('Remove {name}?', {name}),
  text: [t('The Hub stops reading it and deletes its key, then restarts once, about 30 seconds later. To use it again, pair it again.'),
   info.rooms?.length ? t('Rooms that measure with it: {rooms}.', {rooms: info.rooms.join(', ')}) : ''].filter(Boolean).join(' '),
  confirm: t('Remove'), danger: true}), 'danger', 'trash', {'data-forget': address})));
 return out;
}

/* ---- Pair a sensor: the E32 searches, the panel shows what it hears ---- */
// start: ask the E32 to search (Search); without it, follow a search that already runs (one started before, here or on
// the E32's page) until it is done.
async function startScan(start = true) {
 const ctx = state.ctx;
 if (!ctx || ctx.readOnly) return;
 const kept = start ? [] : state.scan?.sensors || [];
 const run = state.scan = {running: true, sensors: kept, error: null, full: false, paired: null, max: MAX_SENSORS,
  discovery: ctx.model.live?.discovery != null};
 redraw();
 const alive = () => state.scan === run && run.running && state.root?.isConnected && state.ctx?.item === 'pair' && state.screen === 'pair';
 if (start) {
  try { await ctx.action('scan'); } catch (e) { if (state.scan === run) { run.running = false; run.error = e.text; redraw(); } return; }
 }
 while (alive()) {
  await sleep(POLL_BLE_MS);
  if (!alive()) break;
  try {
   const r = await state.ctx.action('scan_result');
   if (state.scan !== run) return;
   Object.assign(run, {sensors: r.sensors || [], full: r.full === true, paired: r.paired, max: r.max || MAX_SENSORS,
    discovery: r.discovery != null});
   if (r.done) run.running = false;
  } catch (e) { if (state.scan !== run) return; run.running = false; run.error = e.text; }
  if (state.screen === 'pair') redraw();
 }
 // Left the screen: no poller stays behind (the E32 has four web sessions); what was found stays.
 if (state.scan === run) run.running = false;
}
function pairScreen(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit, out = [head(ctx, t('Pair a sensor'), t(SCREENS.pair[1]))];
 if (m.supported === false) return [...out, kit.notice(t(ERRORS.e32_settings_update_required), 'info')];
 // Opened from Pair a sensor: search at once. Opened while a search runs (E32 1.4.2: queued or running; older firmware:
 // the panel's own, younger than 95 s): follow it, Search stays off until it is done. An automatic scan of the E32
 // (it reads its paired sensors) is no search: Search stays on.
 const follow = !!m.live?.searching && state.followed !== m;
 if (!ctx.readOnly && !state.scan?.running && (state.autostart || follow)) {
  const start = state.autostart;
  state.autostart = false; state.followed = m;
  queueMicrotask(() => startScan(start));
 }
 const scan = state.scan, running = !!scan?.running || follow, found = scan?.sensors || [];
 const atMax = scan?.paired != null ? scan.paired >= scan.max : m.paired >= (m.max || MAX_SENSORS);
 const searching = (scan ? scan.discovery : m.live?.discovery != null) ? t('Searching… (up to 90 s)') : t('Searching nearby…');
 if (running) out.push(h('div', {class: 'dv-status', 'data-status': 'searching'}, kit.statusLine(searching, 'accent')));
 out.push(errorLine(kit, scan?.error));
 const again = button(kit, t('Search nearby'), () => startScan(), found.length ? 'outlined' : 'filled', 'magnify', {disabled: ctx.readOnly || running, 'data-search': ''});
 if (!running) out.push(h('div', {class: 'dv-actions'}, again));
 if (atMax) out.push(kit.notice(t('You can add at most 8 Bluetooth devices.'), 'warning'));
 if (scan?.full) out.push(kit.notice(t('More devices were received than this list can hold. Search again nearer to the device you want to add.'), 'info'));
 if (found.length) {
  out.push(h('p', {class: 'help dv-lead', text: t('Choose your sensor.')}));
  const list = h('div', {class: 'card list', 'data-list': 'found'});
  for (const d of found) {
   const sig = signal(d.rssi), type = TYPES[d.kind] ? NAMES[d.kind] : null;
   list.append(item(kit, {name: 'bluetooth', label: d.name || t('Unnamed Bluetooth device'), data: {found: d.address},
    lines: [[hex(d.address), sig ? t(sig[0]) : ''].filter(Boolean).join(' · ')],
    chips: [d.known ? [t('Already added'), 'rest', 'check'] : type ? [type, 'accent'] : null],
    disabled: d.known || atMax || ctx.readOnly, onClick: () => openForm(d)}));
  }
  out.push(list);
 } else if (running) out.push(h('div', {class: 'dv-wait', role: 'status', 'aria-label': searching}, kit.skeleton('rows', 3)));
 else if (scan && !scan.error) out.push(h('div', {class: 'ot-card'}, kit.empty({icon: 'bluetooth', text: t('No devices found yet. Start a search and wake the sensor if needed.')})));
 return out;
}
function formOf(d) {
 const profile = TYPES[d.kind] ? d.kind : null;
 return {address: d.address, heard: d.name || '', rssi: d.rssi, name: d.name || '', profile, guessed: !!profile,
  encryption: profile ? (TYPES[profile].includes(d.encryption) ? d.encryption : TYPES[profile][0]) : null, bindkey: '', errors: {}, base: null, busy: false};
}
function openForm(d) {
 state.form = formOf(d);
 show('pair/' + d.address);
}
function pairForm(ctx, address) {
 const {kit, t, hass, model: m} = ctx, {h} = kit;
 // A link or a reload: the form from what the E32 heard (#devices/pair/<address> reads it), else empty.
 if (!state.form || state.form.address !== address) state.form = formOf({address, ...(m.live?.heard || {})});
 const f = state.form, sig = signal(f.rssi);
 const out = [head(ctx, f.heard || t('Unnamed Bluetooth device'), [t('Address {address}', {address: hex(address)}), sig ? t(sig[0]) : ''].filter(Boolean).join(' · '))];
 const fields = {};
 const add = (key, api) => { fields[key] = api; if (f.errors[key]) api.setError(f.errors[key]); return api.el; };
 const name = add('name', kit.fields.text({key: 'name', label: t('Name'), value: f.name, hass, maxlength: 40, required: true, disabled: ctx.readOnly,
  help: t('At most 40 characters (fewer with special letters).'), onChange: v => { f.name = v; }}));
 const help = {pvvx_thermometer: t('Thermometer with pvvx software (BTHome)'), shelly_ht_display: NAMES.shelly_ht_full,
  xiaomi_monitor_3: `${NAMES.xiaomi_full} · ${t(ENCRYPTIONS.mibeacon_v4_v5)}`};
 const type = add('profile', kit.fields.segmented({key: 'profile', label: t('Sensor type'), value: f.profile, hass, disabled: ctx.readOnly,
  help: f.guessed ? t('Guessed from the device name: check it.') : null,
  options: Object.keys(TYPES).map(value => ({value, label: NAMES[value], help: help[value]})),
  onChange: v => { f.profile = v; f.guessed = false; f.encryption = TYPES[v][0]; delete f.errors.profile; redraw(); root().querySelector(`[data-fk="profile:${v}"]`)?.focus(); }}));
 const parts = [name, type];
 if (f.profile && TYPES[f.profile].length > 1) parts.push(add('encryption', kit.fields.segmented({key: 'encryption', label: t('Encryption'), value: f.encryption, hass,
  disabled: ctx.readOnly, options: TYPES[f.profile].map(value => ({value, label: t(ENCRYPTIONS[value])})),
  onChange: v => { f.encryption = v; delete f.errors.encryption; redraw(); root().querySelector(`[data-fk="encryption:${v}"]`)?.focus(); }})));
 if (f.profile && f.encryption !== 'none') {
  // The key goes to the E32 once, in the pair action; shown as dots, never kept after it.
  const key = kit.fields.text({key: 'bindkey', label: t('Encryption key (bindkey)'), value: f.bindkey, hass, maxlength: 32, disabled: ctx.readOnly,
   help: t('An encrypted sensor needs its 32-character key (bindkey). The Hub stores it and never shows it again.'), onChange: v => { f.bindkey = v; }});
  Object.assign(key.input, {type: 'password', autocomplete: 'off', spellcheck: false});
  parts.push(add('bindkey', key));
 }
 if (m.known) out.push(kit.notice(t(ERRORS.ble_already_paired), 'info'));
 out.push(h('div', {class: 'card form'}, errorLine(kit, f.base), h('div', {class: 'fields'}, ...parts)));
 out.push(h('div', {class: 'dv-actions'}, button(kit, f.busy ? t('Pairing…') : t('Pair'), () => pair(fields), 'filled', 'bluetooth',
  {disabled: ctx.readOnly || f.busy || !!m.known, 'data-pair-submit': ''})));
 return out;
}
const root = () => state.root;
async function pair(fields) {
 const f = state.form, ctx = state.ctx;
 if (!f || f.busy) return;
 const values = {address: f.address, name: f.name};
 if (f.profile) { values.profile = f.profile; values.encryption = f.encryption; }
 if (f.profile && f.encryption !== 'none' && f.bindkey.trim()) values.bindkey = f.bindkey.trim();
 f.busy = true; f.errors = {}; f.base = null; redraw();
 try {
  const r = await ctx.action('pair', values);
  const restart = r.restart === false ? DONE.ble_saved_restart_later : DONE.ble_saved;
  const sensor = state.scan?.sensors?.find(d => d.address === f.address);
  if (sensor) sensor.known = true;
  state.form = null;  // the key with it
  state.flash = {kind: 'paired', done: 'paired', text: `${ctx.t('{name} paired.', {name: values.name.trim()})} ${ctx.t(restart)}`};
  ctx.navigate(routeTo('bluetooth'));
 } catch (e) {
  if (state.form !== f) return;
  f.busy = false;
  if (fields[e.field]) f.errors[e.field] = e.text; else f.base = e.text;
  redraw();
  root()?.querySelector(`[data-field="${CSS.escape(e.field)}"] input, [data-field="${CSS.escape(e.field)}"] button`)?.focus();
 }
}

/* ---- On EMS (read-only) ---- */
function busScreen(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit, bus = m.live?.bus, out = [head(ctx, t('On EMS'), t(SCREENS.bus[1]))];
 if (bus == null || !bus.length) return [...out, h('div', {class: 'ot-card'}, kit.empty({icon: 'fire', text: t(bus == null ? 'The Hub has not reported them yet.' : 'Nothing heard yet.')}))];
 out.push(h('div', {class: 'card list', 'data-list': 'bus'}, ...bus.map(d => item(kit, {name: BUS_ICON[d.role] || 'devices', label: d.name || t(ROLES[d.role] || 'EMS device'),
  data: {bus: d.address}, lines: [[d.name ? t(ROLES[d.role] || 'EMS device') : '', d.address].filter(Boolean).join(' · ')]}))));
 return out;
}

/* ---- #devices/batteries (1.4.2, HA-BATTERIES): every battery on one list, the limit in its head ---- */
// The backend's item "batteries" (settings_devices.py, device_battery.collect): {limit_pct, limits, live.devices: [{id, name,
// room, room_name, kind, pct, low, reported_at, source, entity_id}]}, low first. Read from Home Assistant alone (no E32 sign-in).
const BATTERY_KINDS = Object.freeze({thermometer: ['Bluetooth sensor', 'bluetooth'], valve: ['Radiator valve', 'valve'], manifold_valve: ['Manifold valve', 'valve'],
 contact: ['Window or door contact', 'window'], setting_device: ['Set with', 'thermostat'],
 temperature_source: ['Temperature source', 'thermometer'], gateway: ['Gateway', 'gateway']});
const BATTERY_STYLE = `.dv-bat .ot-card-head{margin-bottom:var(--ot-s2)}.dv-bat>.field{border-top:0;padding-top:0}
.dv-bat>.dv-inner{margin-top:var(--ot-s3)}.dv-bat>.ot-empty{padding:var(--ot-s4) var(--ot-s2)}.dv-bat .btn.ot-more{min-height:44px}
.dv-bat .ot-seg-btn{min-height:44px;min-width:44px}`;
// The row on #devices: how many devices report a battery, a red label while one is low.
function batteriesRow(ctx) {
 const {kit, t, model: m} = ctx, b = m.live?.batteries;
 if (!b) return null;
 const line = !b.devices ? t('No device reports a battery.') : b.devices === 1 ? t('1 device') : t('{n} devices', {n: b.devices});
 return item(kit, {name: 'battery', label: t('Batteries'), lines: [line], data: {block: 'batteries'}, route: routeTo('batteries'), onClick: () => show('batteries'),
  chips: [b.low ? [t('{n} low', {n: b.low}), 'attention', 'alert'] : null]});
}
function batteriesScreen(ctx) {
 const {kit, t, model: m, lang, hass} = ctx, {h} = kit, rows = m.live?.devices || [];
 const lows = rows.filter(r => r.low).length;
 const head = rows.length ? [rows.length === 1 ? t('1 device') : t('{n} devices', {n: rows.length}), lows ? t('{n} low', {n: lows}) : ''].filter(Boolean).join(' · ') : '';
 const limit = ctx.field('segmented', 'limit_pct', {label: t('Warn below'), help: t('Below this a battery counts as low: on this list, in the messages and on the dashboard.'),
  more: t('The Hub keeps its own 20 % for the radiator valves it drives itself: at 20 % and below such a valve also shows Radiator valve problem.'),
  options: (m.limits || [15, 20, 25, 30]).map(v => ({value: v, label: kit.together(`${kit.number(v, lang, 0)} %`)}))});
 const body = card(kit, {icon: 'battery', title: t('Batteries'), summary: head, cls: 'dv-bat', data: {card: 'batteries'}}, limit);
 if (!rows.length) { body.append(kit.empty({icon: 'info', text: t('No device reports a battery.')})); return [body]; }
 const list = h('div', {class: 'card list dv-inner', 'data-list': 'batteries'});
 for (const r of rows) {
  const [kind, name] = BATTERY_KINDS[r.kind] || BATTERY_KINDS.thermometer;
  const when = r.reported_at ? kit.time.moment(hass, r.reported_at) : '';
  list.append(item(kit, {name, label: r.name, data: {battery: r.id, low: r.low === true ? 'true' : r.low === false ? 'false' : 'unknown'},
   lines: [(r.kind === 'manifold_valve' ? [t(kind)] : [r.room_name || t('Not in a room'), t(kind)]).join(' · '), when ? t('last reported {moment}', {moment: when}) : ''],
   value: r.pct != null ? `${kit.number(r.pct, lang, 0)} %` : r.low === false ? t('Fine') : r.low == null ? t('No report') : '',
   chips: [r.low ? [t('Low'), 'attention', 'alert'] : null]}));
 }
 body.append(list);
 return [body];
}

/* ---- #devices/shelly-add and #devices/valve-add (1.4's forms, in a card) ---- */
function addDevice(ctx) {
 const {kit, t} = ctx;
 // The password goes to the E32 only (settings_devices.py): never in a model, an error or the log; shown as dots.
 const password = ctx.field('text', 'password', {label: t('Device password'), maxlength: 64,
  help: t('The password you set in the Shelly app. It goes to the Hub only, which keeps a fingerprint of it; Home Assistant does not keep it. Leave it empty if the device has none.')});
 Object.assign(password.querySelector('input'), {type: 'password', autocomplete: 'new-password'});
 return kit.h('div', {class: 'card form'}, kit.h('div', {class: 'fields'},
  ctx.field('text', 'ip', {label: t('IP address'), maxlength: 15, placeholder: '192.168.1.40',
   help: t('For example 192.168.1.40. When you save, the Hub asks the device who it is, which takes up to 16 seconds.')}),
  ctx.field('radio', 'kind', {label: t('What does it do?'), options: [
   {value: 'auto', label: t('As the device says'), help: t('The Hub asks the device what it is when you save.')},
   ...Object.entries(JOBS).map(([value, label]) => ({value, label: t(label)}))]}),
  ctx.field('text', 'label', {label: t('Name'), placeholder: t('Standard name'), help: t('The name the Hub and Home Assistant show. Leave it empty to use the standard name; the device\'s own name is offered on its row after you add it. At most 32 bytes (letters with accents count as two).')}),
  password), kit.more(t(MORE['shelly-add']), ctx.lang));
}
function addValve(ctx) {
 const {kit, t, model: m} = ctx;
 if (!m.gateways?.length) return kit.h('div', {class: 'ot-card'}, kit.empty({icon: 'radiator', text: t('There is no BLU Gateway in the list yet. Add one first.')}));
 // A valve the gateway's search found, or the gateway it came from: filled in, to be saved.
 const fill = state.prefill;
 state.prefill = null;
 if (fill) {
  if (fill.gateway && m.gateways.some(g => String(g.n) === fill.gateway)) ctx.values.gateway = fill.gateway;
  if (fill.valve != null) { ctx.values.valve = fill.valve; ctx.values.name = fill.name; }
 }
 return kit.h('div', {class: 'card form'}, kit.h('div', {class: 'fields'},
  ctx.field('select', 'gateway', {label: NAMES.gateway, help: t('The gateway the valve is paired with.'),
   options: m.gateways.map(g => ({value: String(g.n), label: `${g.label || NAMES.gateway} (${g.ip})`}))}),
  ctx.field('number', 'valve', {label: t('Valve number'), step: 1, min: m.valve_range[0], max: m.valve_range[1],
   help: t('The number the gateway gave the valve, from 200 to 299.')}),
  ctx.field('text', 'name', {label: t('Name'), placeholder: t('Standard name'), help: t('Optional. Leave it empty to use the standard name; the Hub asks the gateway for the valve\'s own name and offers it on its row. At most 32 bytes (letters with accents count as two).')}),
  valveNotes(ctx, fill)), kit.more(t(MORE['valve-add']), ctx.lang));
}

// The editable values: a sensor's name and the room it measures for (#devices/sensor/<address>); the add forms.
function values(m) {
 if (m.screen === 'shelly-add') return {ip: '', kind: 'auto', label: '', password: ''};
 if (m.screen === 'batteries') return {limit_pct: m.limit_pct};
 if (m.screen === 'valve-add') {
  const g = m.gateways?.find(x => x.valves.length < m.max_valves) || m.gateways?.[0];
  let valve = m.valve_range?.[0] ?? 200;
  while (g && g.valves.includes(valve)) valve++;
  return {gateway: g ? String(g.n) : '', valve, name: ''};
 }
 if (m.screen === 'sensor' && !m.missing) return {name: m.live?.shown || m.own_name || '', measures_for: m.measures_for || ''};
 return {};
}
// What a sensor's save sends: only what you changed ("" for no room is null).
function sensorSave(v, m) {
 const was = values(m), out = {};
 if (String(v.name ?? '').trim() !== String(was.name).trim()) out.name = String(v.name ?? '').trim();
 if ((v.measures_for || '') !== was.measures_for) out.measures_for = v.measures_for || null;
 return out;
}

const STYLE = `.dv{display:grid;gap:var(--ot-s3)}.dv>*{margin:0}.page:has(.dv-head)>.head{display:none}.dv-head{margin-bottom:var(--ot-s1)}
.dv .notice,.dv .inline-error{margin:0}.dv-toolbar{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:44px}.dv-toolbar.end{justify-content:flex-end}
.dv-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.dv-remove{margin-top:var(--ot-s4);display:flex}
.dv-row .row-text{gap:4px}.dv-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:2px}
.dv-value{flex:none;font-size:var(--ot-text-l);font-variant-numeric:tabular-nums;white-space:nowrap}
.dv-row.static{cursor:default}.dv-row.static:hover .row-label{color:inherit}button.dv-row:disabled{cursor:default;opacity:1}
button.dv-row:disabled .row-label{color:var(--ot-muted)}button.dv-row:disabled:hover .row-label{color:var(--ot-muted)}
.dv-row .btn.icon{flex:none;margin:-8px -8px -8px 0}
.dv-inner{margin:0 calc(-1 * var(--ot-s4))}.ot-card>.dv-inner{border-left:0;border-right:0;border-radius:0}
.ot-card>.dv-actions,.ot-card>.dv-status,.ot-card>.help,.ot-card>.inline-error,.ot-card>[data-status],.ot-card>.dv-done,.ot-card>.ot-skeleton{margin-top:var(--ot-s3)}
.ot-card>.dv-inner+.dv-actions{margin-top:var(--ot-s2)}.dv-none{padding:var(--ot-s3) var(--ot-s4)}
.dv-readings{display:flex;flex-wrap:wrap;align-items:flex-end;gap:var(--ot-s5)}.dv-sensor{display:grid;gap:var(--ot-s2)}
.dv-search{display:grid;gap:var(--ot-s3)}.dv-search>:not(.dv-inner){margin:0!important}.dv-lead{margin-bottom:calc(-1 * var(--ot-s1))!important}
.card.form>.ot-more-wrap{padding:0 0 var(--ot-s3)}
.dv-facts{display:flex;align-items:center;gap:var(--ot-s3);flex-wrap:wrap}.dv-fact{display:grid;gap:2px;flex:1 1 auto;min-width:0}
.dv-ip{font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.dv-why{padding:0 var(--ot-s1)}
.dv-auto{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:calc(-1 * var(--ot-s2))}
.dv-acts{display:flex;align-items:center;flex:none}.dv-namerow{display:flex;align-items:center;flex-wrap:wrap;gap:var(--ot-s2)}.dv-name{font-size:var(--ot-text-l);overflow-wrap:anywhere}
.dv-rename,.dv-suggest{display:grid;gap:var(--ot-s2);margin-top:var(--ot-s3)}.dv-inner>.dv-rename,.dv-inner>.dv-suggest{margin:0;padding:var(--ot-s3) var(--ot-s4);border-top:1px solid var(--ot-divider)}
.dv-rename .help,.dv-suggest .help,.dv-bytes{margin:0}.dv-bytes[data-tone=bad]{color:var(--ot-attention-ink)}
.ot-value[data-tone=attention] .ot-value-figure{color:var(--ot-attention-ink)}
@media(max-width:420px){.dv-inner{margin:0 calc(-1 * var(--ot-s3))}.dv-none{padding:var(--ot-s3)}.dv-value{font-size:var(--ot-text-m)}}`;

// The title of a screen while its model loads (its own head replaces it then).
const LOADING = {bluetooth: 'Bluetooth sensors', pair: 'Pair a sensor', shelly: 'Shelly devices', zigbee: 'Zigbee devices', bus: 'On EMS', sensor: 'Bluetooth sensors',
 device: 'Shelly devices', batteries: 'Batteries'};

// 1.4.5 (HA-PANEL-145, the module budget): Shelly devices is its own module (emthera-settings-devices_shelly.js), loaded
// with this one; this section registers once its part is here, with the part's texts and errors, so no screen draws
// before it can. A part that does not load leaves the section unloaded, as a section module that does not load.
const PARTS = ['devices_shelly'];
let shellyScreen = null, deviceScreen = null, valveNotes = null, sensorDetails = null, zigbeeScreen = null, zigbeeLine = null, registered = false;
function register() {
 const parts = PARTS.map(name => window.OpenThermostatSettingsParts?.[name]);
 if (registered || parts.some(part => !part)) return;
 registered = true;
 window.removeEventListener('openthermostat-settings-part', register);
 const texts = {nl: Object.assign({}, TEXTS.nl, ...parts.map(part => part.texts.nl))};
 const errors = Object.assign({}, ERRORS, ...parts.map(part => part.errors));
 for (const part of parts) part.useErrors?.(errors);
 // The part's screens share this section's state, helpers and error table (its address, redraw, flash and cards).
 ({shellyScreen, deviceScreen, valveNotes, sensorDetails, zigbeeScreen, zigbeeLine} = parts[0].build({ERRORS: errors, SCREENS, JOBS, deviceName, valveName, standardName, sleep, icon, card, button, item, problem, state,
  routeTo, show, redraw, head, saved, flash, errorLine, POLL_GATEWAY_MS, GATEWAY_MS}));
 (window.OpenThermostatSettingsSections ||= []).push(['devices', {
 title: (model, item) => TITLES[item] || (item && SCREEN.test(item) ? LOADING[item.split('/')[0]] : null) || 'Devices',
 subtitle: (model, item) => SUBTITLES[item] || null,
 texts,
 errors,
 cards: true,
 values,
 // The screen above: a block's list, the search above its form; the add forms go back to the screen they came from.
 parent: item => {
  if (item === 'valve-add' && state.valveFrom) return {route: routeTo('device/' + state.valveFrom.id), label: state.valveFrom.name};
  if (item === 'shelly-add' || item === 'valve-add') return {route: routeTo('shelly'), label: 'Shelly devices'};
  const up = SCREEN.test(item) ? parentOf(item) : 'list';
  return {route: routeTo(up), label: up === 'list' ? 'Devices' : up === 'pair' ? 'Devices found' : SCREENS[up][0]};
 },
 // A sensor's screen: only what you changed; the add forms as they are; the blocks have nothing to save.
 toSave: (v, m) => {
  if (m.screen === 'valve-add') state.valveGateway = v.gateway;
  return m.screen === 'sensor' ? sensorSave(v, m) : m.screen ? v : {};
 },
 // A new name on the E32 restarts it once: asked first (Configure's words).
 confirm: (v, m, ctx) => (m.screen === 'sensor' && sensorSave(v, m).name !== undefined ? restartQuestion(ctx) : null),
 // After adding: the list the device or valve went into, with what was added; after forgetting or removing: the list.
 saved: (model, item) => {
  const done = model.live?.saved;
  if (item === 'shelly-add' && done?.done === 'added') {
   const name = done.name || NAMES[done.kind] || '';
   state.flash = {kind: 'shelly', done: 'added', make: t => t('{name} added.', {name})};
   return routeTo('shelly');
  }
  if (item === 'valve-add' && done?.done === 'valve_added') {
   const g = (model.gateways || []).find(x => String(x.n) === String(state.valveGateway));
   const found = g && state.gateway?.id === g.id ? state.gateway.result?.valves?.find(v => v.id === done.valve) : null;
   if (found) found.known = true;
   state.flash = {kind: 'valve', done: 'valve_added', make: t => t('{name} added.', {name: t('Valve {id}', {id: done.valve}) + (done.name ? ` · ${done.name}` : '')})};
   return g ? routeTo('device/' + g.id) : routeTo('shelly');
  }
  if (model.screen === 'sensor' && model.missing && DONE[done?.done]) {
   state.flash = {kind: 'ble', done: done.done, make: t => t(DONE[done.done])};
   return routeTo('bluetooth');
  }
  if (model.screen === 'device' && !model.device && done?.done === 'removed') {
   const name = done.name || NAMES[done.kind] || '';
   state.flash = {kind: 'shelly', done: 'removed', make: t => t('{name} removed.', {name})};
   return routeTo('shelly');
  }
  return null;
 },
 live: (root, hass) => { for (const el of root.querySelectorAll('.page-col .dv [data-live]')) el._live?.(hass); },
 render: ctx => {
  const {kit} = ctx, el = kit.h('div', {class: 'dv'});
  state.ctx = ctx; state.root = el; state.item = ctx.item;
  if (ctx.item === 'shelly-add' || ctx.item === 'valve-add') {
   moveTo(ctx.item);
   el.dataset.screen = ctx.item;
   el.append(ctx.item === 'shelly-add' ? addDevice(ctx) : addValve(ctx), kit.h('style', {text: STYLE + BATTERY_STYLE}));
   return el;
  }
  const moved = moveTo(screenOf(ctx.item));
  // What was just added, paired or forgotten belongs to the model read after it.
  const f = state.flash;
  if (f && !f.model) { f.model = ctx.model; if (f.make) f.text = f.make(ctx.t); }
  el.append(...drawScreen(ctx).filter(Boolean), kit.h('style', {text: STYLE + BATTERY_STYLE}));
  el.dataset.screen = state.screen.split('/')[0];
  if (moved) focusTitle(el);
  return el;
 }
}]);
}
window.addEventListener('openthermostat-settings-part', register);
register();
