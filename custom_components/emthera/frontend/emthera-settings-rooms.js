/* The settings panel's section Rooms (1.4; 1.4.1 phase 2): the rooms as cards, and one room's whole screen in collapsible
   sections (HA-INSTELPANEEL-FASE2.nl.md 3.1): General, Temperature, Week program (the week planner itself, CONTRACT-1.4.1
   §4), Windows and doors, Radiator valves, Persons, Notifications for this room, Temperature limits, and Remove room.
   Backend settings_rooms.py (CONTRACT-1.4.1 §1: the room model, its save keys and the form's codes); the kit and the
   core: emthera-settings-kit.js, emthera-settings.js. Live values (temperatures, what the room does now,
   batteries) come from hass.states and follow it without a redraw. Texts: TEXTS, English key; Configure's words for
   the same settings, word for word (test/ha-settings-texts.test.cjs). */
const TEXTS = {
 nl: {
  'Set to manual by Home Assistant at {time}': 'Door Home Assistant op handmatig gezet om {time}',
  'Running its own program': 'Eigen programma',
  'Valve control': 'Radiatorkranen aansturen',
  'Use limits between {range} with the minimum not above the maximum, and a temperature without a week program within them.': 'Gebruik grenzen tussen {range} met het minimum niet boven het maximum, en een temperatuur zonder weekprogramma daartussen.',
  'A temperature of the week program is outside the room\'s temperature limits.': 'Een temperatuur van het weekprogramma ligt buiten de temperatuurgrenzen van de ruimte.',
  'A valve paired directly with the Hub can only be a radiator valve in this version.': 'Een kraan die rechtstreeks aan de Hub gekoppeld is, kan in deze versie alleen een radiatorkraan zijn.',
  'The valve of the manifold stays on the Shelly gateway in this version.': 'De kraan van de verdeler blijft in deze versie via de Shelly-gateway lopen.',
  'The name of the valve is too long or has a character that is not allowed.': 'De naam van de kraan is te lang of bevat een teken dat niet mag.',
  'Keeping open only works for a valve behind a Shelly gateway. Switch it off for this valve first.': 'Openhouden kan alleen bij een kraan achter een Shelly-gateway. Zet het eerst uit bij deze kraan.',
  'A floor loop valve cannot be kept open as the water\'s path: choose it in one of the two lists only.': 'Een kraan van een vloergroep kan niet open blijven als weg voor het water: kies hem in maar één van de twee lijsten.',
  'This needs newer Hub software. Update the Hub first (Settings → Updates → Emthera Hub Software), then try again. Nothing has been changed.': 'Hiervoor is nieuwere Hub-software nodig. Werk de Hub eerst bij (Instellingen → Updates → Emthera Hub Software) en probeer het opnieuw. Er is niets gewijzigd.',
  'Something in the form was not valid. Try again.': 'Iets in het formulier klopte niet. Probeer het opnieuw.',
  'Rooms': 'Ruimtes',
  'No room that asks for heat has a thermometer the Hub reads itself. Give one of these rooms such a thermometer, preferably the living room.': 'Geen ruimte die warmte vraagt heeft een thermometer die de Hub zelf leest. Geef een van die ruimtes zo\'n thermometer, het liefst de woonkamer.',
  'If Home Assistant drops out, your week program carries on.': 'Valt Home Assistant weg, dan loopt je weekprogramma door.',
  'After a while without a reading the Hub asks no heat for these rooms.': 'Na een tijdje zonder meting vraagt de Hub voor deze ruimtes geen warmte meer.',
  'New room': 'Nieuwe ruimte',
  'Add room': 'Ruimte toevoegen',
  'The Hub holds at most {max} rooms. Remove a room first.': 'De Hub heeft plaats voor hoogstens {max} ruimtes. Verwijder eerst een ruimte.',
  'On': 'Aan',
  'Heat along only': 'Alleen meeverwarmen',
  'Off': 'Uit',
  'Off until {moment}. Then the room follows its program.': 'Uit tot {moment}. Daarna volgt de ruimte haar programma.',
  'Off until {moment}, then heating along again': 'Uit tot {moment}, daarna weer meeverwarmen',
  'Radiators': 'Radiatoren',
  'Floor heating': 'Vloerverwarming',
  'No temperature yet': 'Nog geen temperatuur',
  'Room name': 'Naam van de ruimte',
  'The name you see in Home Assistant and on the Hub. Up to 40 letters (fewer with accents or emoji); renaming keeps the room and its history.': 'De naam die je in Home Assistant en op de Hub ziet. Maximaal 40 tekens (minder met accenten of emoji); hernoemen behoudt de ruimte en haar geschiedenis.',
  'State': 'Status',
  'On: the room heats as set.': 'Aan: de ruimte verwarmt zoals ingesteld.',
  'This applies when the Hub controls the boiler. Heat along only: the valves open up to the target temperature. The room asks for heat itself only below 8 °C and otherwise warms along with other rooms.': 'Dit geldt als de Hub de ketel regelt. Alleen meeverwarmen: de kranen gaan open tot de gewenste temperatuur. De ruimte vraagt alleen onder 8 °C zelf warmte en warmt verder mee met andere ruimtes.',
  'This applies when the Hub controls the boiler. Off: the room asks for heat only below 8 °C.': 'Dit geldt als de Hub de ketel regelt. Uit: de ruimte vraagt alleen warmte onder 8 °C.',
  'With Heat along only, the room keeps its target. It warms along once the Hub controls the boiler.': 'Bij Alleen meeverwarmen houdt de ruimte haar gewenste temperatuur. Ze warmt mee zodra de Hub regelt.',
  'The room is switched off.': 'De ruimte staat uit.',
  'Off until (optional)': 'Uit tot (optioneel)',
  'After this moment the room follows its program. Empty: off until you or its program turns it on.': 'Na dit moment volgt de ruimte haar programma. Leeg: uit tot jij of haar programma haar weer aanzet.',
  'Heating type': 'Verwarmingstype',
  'Radiators or floor heating. Floor heating warms up slowly.': 'Radiatoren of vloerverwarming. Vloerverwarming warmt langzaam op.',
  'Highest water for the floor': 'Hoogste water voor de vloer',
  'This room gets floor heating. The highest water is now {max}.': 'Deze ruimte krijgt vloerverwarming. Het hoogste water staat nu op {max}.',
  'If you choose 60 °C, the Hub asks the boiler for 60 °C at most. That goes for the radiators too.': 'Kies je 60 °C, dan vraagt de Hub de ketel hoogstens 60 °C. Dat geldt ook voor de radiatoren.',
  'If you leave it, the Hub can ask the boiler for up to {max}. That goes for the floor too.': 'Laat je het staan, dan kan de Hub de ketel tot {max} vragen. Dat geldt ook voor de vloer.',
  'To 60 °C': 'Naar 60 °C',
  'Leave it': 'Zo laten',
  'Manifold {name}: {facts}': 'Verdeler {name}: {facts}',
  'Smart': 'Slim',
  'in use': 'in gebruik',
  'not yet mounted': 'nog niet gemonteerd',
  'Update the Hub to choose the manifold here.': 'Werk de Hub bij om hier de verdeler te kiezen.',
  'Which manifold?': 'Welke verdeler?',
  'Without a smart manifold': 'Zonder slimme verdeler',
  'Also on this manifold: {rooms}': 'Ook op deze verdeler: {rooms}',
  'Set up the manifold': 'Verdeler instellen',
  'Manifold': 'Verdeler',
  'Manifold {n}': 'Verdeler {n}',
  'When you save, this room leaves {what}.': 'Bij het opslaan gaat deze ruimte van {what} af.',
  'The manifolds could not be loaded. Reload the page.': 'De verdelers konden niet worden geladen. Laad de pagina opnieuw.',
  'Temperature sources': 'Temperatuurbronnen',
  'The first one with a fresh value is used; the others are backups. With one source: if it fails, the room stops asking for heat after 30 minutes. A second source, for example a Bluetooth sensor, covers that.': 'De eerste met een actuele waarde wordt gebruikt; de andere zijn reserve. Met één bron: valt die weg, dan vraagt de ruimte na 30 minuten geen warmte meer. Een tweede bron, bijvoorbeeld een Bluetooth-sensor, vangt dat op.',
  'Search by name': 'Zoek op naam',
  'just now': 'zojuist',
  '{n} min ago': '{n} min geleden',
  '{n} h ago': '{n} uur geleden',
  'Set with (optional)': 'Instellen met (optioneel)',
  'A thermostat or radiator valve (for example a tado or TV02), or a number with a target, to set the room with. Home Assistant keeps it at the room\'s temperature; turning it changes the room (until the next switch time with a week program, for good without one). Turn off the device\'s own schedule (manual mode), otherwise it changes the temperature by itself.': 'Kies iets om de ruimte mee in te stellen. Dat is een thermostaat of radiatorkraan, zoals een tado of TV02. Een getal met de gewenste temperatuur kan ook. Home Assistant houdt het op de temperatuur van de ruimte; eraan draaien verandert de ruimte (met een weekprogramma tot de volgende schakeltijd, zonder weekprogramma voorgoed). Zet het eigen programma van het apparaat uit (handmatige stand), anders verandert het de temperatuur zelf.',
  'With On, this valve regulates on its own sensor and often closes before the room is warm; consider valve control with a separate thermometer instead.': 'Op Aan regelt deze kraan op zijn eigen sonde en sluit hij vaak vóór de ruimte warm is; overweeg kraansturing met een losse thermometer.',
  'Last written: {temperature} at {time}': 'Laatst geschreven: {temperature} om {time}',
  'Last turned on the device: {temperature} at {time}': 'Laatst aan het apparaat gedraaid: {temperature} om {time}',
  'Nothing written to it yet.': 'Er is nog niets naartoe geschreven.',
  'Temperature without a week program': 'Temperatuur zonder weekprogramma',
  'The temperature the room keeps when it has no week program, and while the Hub\'s clock is not set yet. Without a week program a manual change becomes this temperature.': 'De temperatuur die de ruimte aanhoudt als ze geen weekprogramma heeft, en zolang de klok van de Hub nog niet gezet is. Zonder weekprogramma wordt een handmatige wijziging deze temperatuur.',
  'Heat along up to': 'Meeverwarmen tot',
  'This is the same setting as the temperature without a week program.': 'Dit is dezelfde instelling als de temperatuur zonder weekprogramma.',
  'This room follows its week program; the valve gets those temperatures.': 'Deze ruimte volgt haar weekprogramma; de kraan krijgt die temperaturen.',
  'Use one fixed temperature': 'Gebruik één vaste temperatuur',
  'Use one fixed temperature?': 'Eén vaste temperatuur gebruiken?',
  'The week program of {name} is removed, and {temperature} becomes its temperature from now on. You can change that temperature here afterwards.': 'Het weekprogramma van {name} wordt verwijderd en {temperature} wordt vanaf nu haar temperatuur. Die temperatuur kun je hier daarna nog wijzigen.',
  'Remove the week program': 'Weekprogramma verwijderen',
  'Now {temperature} from the week program, until {time}': 'Nu {temperature} uit het weekprogramma, tot {time}',
  'Now {temperature} from the week program': 'Nu {temperature} uit het weekprogramma',
  'Now {temperature}: the temperature without a week program': 'Nu {temperature}: de temperatuur zonder weekprogramma',
  'Temporarily {temperature} until {time}': 'Tijdelijk {temperature} tot {time}',
  'Temporarily {temperature}': 'Tijdelijk {temperature}',
  'Now {temperature} from the reset time of {time}': 'Nu {temperature} door het terugzetmoment van {time}',
  'Now {temperature} from a reset time': 'Nu {temperature} door een terugzetmoment',
  '{temperature}: summer mode': '{temperature}: Zomerstand',
  '{temperature}: a window or door is open': '{temperature}: er staat een raam of deur open',
  'Boost until {time}': 'Boost tot {time}',
  'Boost active': 'Boost actief',
  'Use {temperature}': 'Neem {temperature} over',
  'The advice changed in the meantime. Reload the page.': 'Het advies is intussen veranderd. Herlaad de pagina.',
  'There is no advice to use for this room right now. Reload the page.': 'Er is nu geen advies om over te nemen voor deze ruimte. Herlaad de pagina.',
  'Week program': 'Weekprogramma',
  'Every day': 'Elke dag',
  'Start with the standard week program': 'Beginnen met het standaardweekprogramma',
  '“Workdays and weekend”: 20 °C by day, 18 °C while away on workdays, 16 °C at night. You change it afterwards in the week planner. Off: the room keeps its temperature without a week program.': '“Werkdagen en weekend”: overdag 20 °C, 18 °C als je op werkdagen weg bent, ’s nachts 16 °C. Je wijzigt het daarna in de weekplanner. Uit: de ruimte houdt haar temperatuur zonder weekprogramma.',
  'At most four reset times per room.': 'Hoogstens vier terugzetmomenten per ruimte.',
  'Smart warm-up': 'Slim opwarmen',
  'As the house': 'Zoals het huis',
  'No window or door contacts': 'Geen raam- of deurcontacten',
  'Remove room': 'Ruimte verwijderen',
  'Remove {name}?': '{name} verwijderen?',
  'The Hub forgets this room and its week program. The room also disappears in Home Assistant. This cannot be undone.': 'De Hub vergeet deze ruimte en haar weekprogramma. Ook in Home Assistant verdwijnt de ruimte. Dit kan niet ongedaan worden gemaakt.',
  '\'{name}\' is removed.': '\'{name}\' is verwijderd.',
  'Give the room a name of up to 40 letters (fewer with accents or emoji).': 'Geef de ruimte een naam van hoogstens 40 tekens (minder met accenten of emoji).',
  '{source} cannot be used here. Choose a thermostat or a temperature sensor; to set the room with, a thermostat, radiator valve or number.': '{source} kan hier niet gebruikt worden. Kies een thermostaat of temperatuursensor; om mee in te stellen een thermostaat, radiatorkraan of getal.',
  '{source} cannot be used: its name in Home Assistant is longer than 80 characters.': '{source} kan niet gebruikt worden: de naam in Home Assistant is langer dan 80 tekens.',
  '{source} does not exist in Home Assistant.': '{source} bestaat niet in Home Assistant.',
  '{source} reports no current temperature. Choose a thermostat that measures the room, or a temperature sensor.': '{source} meldt geen actuele temperatuur. Kies een thermostaat die de ruimte meet, of een temperatuursensor.',
  '{source} does not report a temperature (°C or °F). Choose a temperature sensor.': '{source} meldt geen temperatuur (°C of °F). Kies een temperatuursensor.',
  'Choose 1 to 4 temperature sources.': 'Kies 1 tot 4 temperatuurbronnen.',
  'A source is in the list twice.': 'Een bron staat twee keer in de lijst.',
  'Another room has this name.': 'Een andere ruimte heeft deze naam.',
  'The Hub cannot set the room with this device. Choose another one.': 'De Hub kan niet met dit apparaat instellen. Kies een ander.',
  'Reset time {line}: choose a time, at least one day and a temperature in whole or half degrees.': 'Terugzetmoment {line}: kies een tijd, minstens één dag en een temperatuur in hele of halve graden.',
  'Reset time {line}: the temperature is outside the room\'s temperature limits.': 'Terugzetmoment {line}: de temperatuur ligt buiten de temperatuurgrenzen van de ruimte.',
  'Reset time {line}: another reset time is already set for that day and time.': 'Terugzetmoment {line}: op die dag en dat tijdstip staat al een terugzetmoment.',
  'The Hub did not accept the reset times. Check the days, the times and the temperatures.': 'De Hub heeft de terugzetmomenten niet aangenomen. Controleer de dagen, de tijden en de temperaturen.',
  'Choose a moment in the future (before 2100) for “Off until”, or leave it empty.': 'Kies voor “Uit tot” een moment in de toekomst (voor 2100), of laat het leeg.',
  'The Hub already has 8 rooms. Remove a room first.': 'De Hub heeft al 8 ruimtes. Verwijder eerst een ruimte.',
  'This room is no longer on the Hub.': 'Deze ruimte staat niet meer op de Hub.',
  'Learning': 'Leren',
  'Learn again': 'Opnieuw leren',
  'Learn again after a change to the radiators or the floor heating': 'Opnieuw leren na een verandering aan de radiatoren of de vloerverwarming',
  'Clears how fast this room warms up and cools down, its morning check and its free heat. The Hub learns them again by itself; the week program and the settings stay.': 'Wist hoe snel deze ruimte opwarmt en afkoelt, de ochtendcontrole en de gratis warmte. De Hub leert ze vanzelf opnieuw; het weekprogramma en de instellingen blijven.',
  'Clear what the Hub learned for {name}?': 'Wis wat de Hub voor {name} leerde?',
  'It learns again by itself; the week program stays.': 'Het leert vanzelf opnieuw; het weekprogramma blijft.',
  'Cleared: the Hub starts learning {name} again.': 'Gewist: de Hub begint opnieuw te leren voor {name}.',
  'Reaches {temperature} {pct} % of the time ({days} days)': 'Haalt {temperature} in {pct} % van de tijd ({days} dagen)',
  'Still counting: day {n} of {m}': 'Nog aan het tellen: dag {n} van {m}',
  'This Hub software cannot start learning again on request. Update the Hub first (Settings → Updates → Emthera Hub Software).': 'Deze Hub-software kan niet op verzoek opnieuw beginnen met leren. Werk de Hub eerst bij (Instellingen → Updates → Emthera Hub Software).',
  'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.': 'De Hub heeft geen vrije websessie: sluit Hub-pagina\'s die je niet gebruikt, of wacht twee minuten, en probeer het opnieuw.',
  'The Hub did not clear what it learned. Check the connection and try again.': 'De Hub heeft niet gewist wat hij geleerd heeft. Controleer de verbinding en probeer het opnieuw.',
  'The rooms were changed on the Hub twice while saving. Nothing was saved; try again.': 'De ruimtes zijn tijdens het opslaan twee keer op de Hub gewijzigd. Er is niets opgeslagen; probeer het opnieuw.',
  'The rooms no longer fit on the Hub (4 KB). Use shorter names, fewer sources or fewer switch times. Nothing was saved.': 'De ruimtes passen niet meer op de Hub (4 KB). Gebruik kortere namen, minder bronnen of minder schakeltijden. Er is niets opgeslagen.',
  'The Hub has no storage space left for its rooms. Remove a room you no longer use, or a few switch times, and save again. Nothing was saved.': 'De Hub heeft geen opslagruimte meer voor zijn ruimtes. Verwijder een ruimte die je niet meer gebruikt, of een paar schakeltijden, en sla opnieuw op. Er is niets opgeslagen.',
  'You set the room with a device, or the Hub drives it as a valve. Choose one of the two.': 'Met een apparaat stel je de ruimte in, of de Hub stuurt het als kraan aan. Kies een van de twee.',
  'Choose one of the people in the list.': 'Kies een van de personen in de lijst.',
  'The Hub could not confirm the change. Reload the page to see what is saved.': 'De Hub kon de wijziging niet bevestigen. Laad de pagina opnieuw om te zien wat er is opgeslagen.',
  'The Hub could not be reached. Nothing was saved.': 'De Hub was niet bereikbaar. Er is niets opgeslagen.',
  'The Hub sent rooms this version cannot read. Update the Hub software and the integration together.': 'De Hub stuurde ruimtes die deze versie niet kan lezen. Werk de Hub-software en de integratie samen bij.',
  'The Hub no longer accepts the saved password. Home Assistant asks for the new one: Settings → Devices & services → Emthera → Re-authenticate.': 'De Hub accepteert het bewaarde wachtwoord niet meer. Home Assistant vraagt om het nieuwe: Instellingen → Apparaten en diensten → Emthera → Opnieuw verifiëren.',
  'The Hub did not accept the room. Nothing was saved.': 'De Hub heeft de ruimte niet aangenomen. Er is niets opgeslagen.',
  'The Hub did not accept the week program. Check it in the week planner.': 'De Hub heeft het weekprogramma niet aangenomen. Controleer het in de weekplanner.',
  'General': 'Algemeen',
  'Temperature': 'Temperatuur',
  'Windows and doors': 'Ramen en deuren',
  'Radiator valves': 'Radiatorkranen',
  'People': 'Personen',
  'Notifications for this room': 'Meldingen voor deze ruimte',
  'Temperature limits': 'Temperatuurgrenzen',
  'The radiator valves could not be read. Reload.': 'De radiatorkranen konden niet gelezen worden. Herlaad.',
  'Reload': 'Opnieuw laden',
  'Could not be read': 'Niet te lezen',
  'Everyone with a phone': 'Iedereen met een telefoon',
  'window open': 'raam open',
  'too cold': 'te koud',
  'sensor silent': 'sensor stil',
  'battery low': 'batterij bijna leeg',
  'Resets at {time} to {value}': 'Om {time} terug naar {value}',
  'At {time} to {value}': 'Om {time} naar {value}',
  'Room': 'Ruimte',
  'No rooms yet. Add your first room.': 'Nog geen ruimtes. Voeg je eerste ruimte toe.',
  '1 room': '1 ruimte',
  '{n} rooms': '{n} ruimtes',
  '{temperature} now': 'nu {temperature}',
  '1 source': '1 bron',
  '{n} sources': '{n} bronnen',
  'set with {name}': 'instellen met {name}',
  'No week program': 'Geen weekprogramma',
  'Reset times': 'Terugzetmomenten',
  'Windows: {n}': 'Ramen: {n}',
  'doors: {n}': 'deuren: {n}',
  '1 valve': '1 kraan',
  '{n} valves': '{n} kranen',
  'No radiator valves': 'Geen radiatorkranen',
  'Follows the house': 'Volgt het huis',
  'The first one with a fresh value is used; the others are backups.': 'De eerste met een actuele waarde wordt gebruikt; de andere zijn reserve.',
  'A thermostat or valve you set the room with.': 'Een thermostaat of kraan waarmee je de ruimte instelt.',
  'The target temperature, the temperature without a week program and the program stay within these limits.': 'De gewenste temperatuur, de temperatuur zonder weekprogramma en het programma blijven binnen deze grenzen.',
  'Lowest room temperature': 'Laagste temperatuur',
  'Highest room temperature': 'Hoogste temperatuur',
  'The week planner is not loaded on this page.': 'De weekplanner is op deze pagina niet geladen.',
  'Leave without saving the week program?': 'Weggaan zonder het weekprogramma op te slaan?',
  'What you changed in the week program of {name} is lost.': 'Wat je in het weekprogramma van {name} hebt gewijzigd, gaat verloren.',
  'Leave': 'Weggaan',
  'Choose at most eight different sensors.': 'Kies hoogstens acht verschillende sensoren.',
  'Choose window, door or opening sensors only.': 'Kies alleen raam-, deur- of openingssensoren.',
  'A sensor is a window or a door, not both: choose it in one of the two fields.': 'Een sensor is een raam of een deur, niet allebei: kies hem in een van de twee velden.',
  'The pause delay lies between 0 and 30 minutes.': 'De pauzevertraging ligt tussen 0 en 30 minuten.',
  'This valve is already used, here or in another room.': 'Deze kraan is al in gebruik, hier of in een andere ruimte.',
  'Choose the valve\'s model.': 'Kies het model van de kraan.',
  'The Hub drives at most 16 radiator valves, 24 with the BLU Gateway (Hub 1.1).': 'De Hub stuurt hoogstens 16 radiatorkranen aan, 24 met de BLU Gateway (Hub 1.1).',
  'Choose a radiator valve from the list (not an Emthera thermostat or this room\'s temperature source).': 'Kies een radiatorkraan uit de lijst (geen Emthera-thermostaat of temperatuurbron van deze ruimte).',
  'A room has at most 8 radiator valves, and at most 4 that are not on the BLU Gateway.': 'Een ruimte heeft hoogstens 8 radiatorkranen, en hoogstens 4 die niet aan de BLU Gateway hangen.',
  'The Hub did not accept the radiator valves.': 'De Hub heeft de radiatorkranen niet aangenomen.',
  'The Hub could not store a room\'s manifold, so it saved nothing. Try again.': 'De Hub kon de verdeler van een ruimte niet opslaan en heeft daarom niets opgeslagen. Probeer het opnieuw.',
  'The Hub has no room for this manifold. Use shorter names, or remove a Shelly device you no longer use.': 'De Hub heeft geen ruimte voor deze verdeler. Gebruik kortere namen, of haal een Shelly-apparaat weg dat je niet meer gebruikt.',
  'A manifold uses this valve. Change the manifold first on the dashboard: Settings → Heating and boiler → Manifold.': 'Een verdeler gebruikt deze kraan. Wijzig eerst de verdeler op het dashboard: Instellingen → Verwarming en ketel → Verdeler.',
  'A manifold uses this valve. Change the manifold first on the Hub: {place}.': 'Een verdeler gebruikt deze kraan. Wijzig eerst de verdeler op de Hub: {place}.',
  'A room uses this valve as a radiator valve. Choose another valve or take it out of that room first.': 'Een ruimte gebruikt deze kraan als radiatorkraan. Kies een andere kraan of haal hem eerst uit die ruimte.',
  'Choose a temperature between {away_range}, or leave it empty for the house away temperature.': 'Kies een temperatuur tussen {away_range}, of laat het veld leeg voor de afwezigheidstemperatuur van het huis.',
  'Choose a person, group, zone or switch that exists.': 'Kies een bestaande persoon, groep, zone of schakelaar.',
  'Choose at least one message, or switch notifications off.': 'Kies minstens één bericht, of zet de meldingen uit.'}};
// The sentence of each code; Configure's own (strings.json options.error), the new parts' as ROOM-BACKEND sends them.
const ERRORS = {
 e32_name_invalid: 'Give the room a name of up to 40 letters (fewer with accents or emoji).',
 e32_source_wrong_domain: '{source} cannot be used here. Choose a thermostat or a temperature sensor; to set the room with, a thermostat, radiator valve or number.',
 e32_source_invalid_id: '{source} cannot be used: its name in Home Assistant is longer than 80 characters.',
 e32_source_not_found: '{source} does not exist in Home Assistant.',
 e32_source_no_temperature: '{source} reports no current temperature. Choose a thermostat that measures the room, or a temperature sensor.',
 e32_source_not_celsius: '{source} does not report a temperature (°C or °F). Choose a temperature sensor.',
 e32_sources_count: 'Choose 1 to 4 temperature sources.',
 e32_rejected_sources: 'Choose 1 to 4 temperature sources.',
 e32_rejected_duplicate_source: 'A source is in the list twice.',
 e32_rejected_duplicate_room: 'Another room has this name.',
 e32_rejected_setpoint: 'The Hub cannot set the room with this device. Choose another one.',
 e32_limits_invalid: 'Use limits between {range} with the minimum not above the maximum, and a temperature without a week program within them.',
 e32_program_outside_limits: 'A temperature of the week program is outside the room\'s temperature limits.',
 e32_valve_keep_open_loop: 'A floor loop valve cannot be kept open as the water\'s path: choose it in one of the two lists only.',
 controller_room_plan_update_required: 'This needs newer Hub software. Update the Hub first (Settings → Updates → Emthera Hub Software), then try again. Nothing has been changed.',
 notification_invalid: 'Something in the form was not valid. Try again.',
 e32_resets_invalid: 'Reset time {line}: choose a time, at least one day and a temperature in whole or half degrees.',
 e32_resets_outside_limits: 'Reset time {line}: the temperature is outside the room\'s temperature limits.',
 e32_resets_same_moment: 'Reset time {line}: another reset time is already set for that day and time.',
 e32_resets_too_many: 'At most four reset times per room.',
 e32_rejected_resets: 'The Hub did not accept the reset times. Check the days, the times and the temperatures.',
 e32_inactive_until_invalid: 'Choose a moment in the future (before 2100) for “Off until”, or leave it empty.',
 e32_room_limit: 'The Hub already has 8 rooms. Remove a room first.',
 e32_room_missing: 'This room is no longer on the Hub.',
 e32_plan_changed: 'The rooms were changed on the Hub twice while saving. Nothing was saved; try again.',
 e32_plan_too_large: 'The rooms no longer fit on the Hub (4 KB). Use shorter names, fewer sources or fewer switch times. Nothing was saved.',
 e32_storage_full: 'The Hub has no storage space left for its rooms. Remove a room you no longer use, or a few switch times, and save again. Nothing was saved.',
 e32_unconfirmed: 'The Hub could not confirm the change. Reload the page to see what is saved.',
 e32_unreachable: 'The Hub could not be reached. Nothing was saved.',
 e32_plan_invalid: 'The Hub sent rooms this version cannot read. Update the Hub software and the integration together.',
 e32_password_changed: 'The Hub no longer accepts the saved password. Home Assistant asks for the new one: Settings → Devices & services → Emthera → Re-authenticate.',
 e32_rejected: 'The Hub did not accept the room. Nothing was saved.',
 e32_rejected_schedule: 'The Hub did not accept the week program. Check it in the week planner.',
 contacts_invalid: 'Choose at most eight different sensors.',
 not_contact_sensor: 'Choose window, door or opening sensors only.',
 contact_window_and_door: 'A sensor is a window or a door, not both: choose it in one of the two fields.',
 contact_delay_invalid: 'The pause delay lies between 0 and 30 minutes.',
 e32_valve_duplicate: 'This valve is already used, here or in another room.',
 e32_valve_model_missing: 'Choose the valve\'s model.',
 e32_valve_limit: 'The Hub drives at most 16 radiator valves, 24 with the BLU Gateway (Hub 1.1).',
 e32_valve_entity_invalid: 'Choose a radiator valve from the list (not an Emthera thermostat or this room\'s temperature source).',
 e32_valve_room_limit: 'A room has at most 8 radiator valves, and at most 4 that are not on the BLU Gateway.',
 e32_valves_rejected: 'The Hub did not accept the radiator valves.',
 e32_manifold_not_stored: 'The Hub could not store a room\'s manifold, so it saved nothing. Try again.',
 e32_manifold_no_room: 'The Hub has no room for this manifold. Use shorter names, or remove a Shelly device you no longer use.',
 e32_valve_is_manifold_valve: 'A manifold uses this valve. Change the manifold first on the dashboard: Settings → Heating and boiler → Manifold.',
 // ronde 4 (V13): a Hub without the manifolds' form: the place on that Hub
 e32_valve_is_manifold_valve_hub: 'A manifold uses this valve. Change the manifold first on the Hub: {place}.',
 e32_manifold_valve_in_room: 'A room uses this valve as a radiator valve. Choose another valve or take it out of that room first.',
 e32_direct_valve_no_loop: 'A valve paired directly with the Hub can only be a radiator valve in this version.',
 e32_manifold_valve_via_gateway: 'The valve of the manifold stays on the Shelly gateway in this version.',
 e32_valve_label_invalid: 'The name of the valve is too long or has a character that is not allowed.',
 e32_keep_open_via_gateway: 'Keeping open only works for a valve behind a Shelly gateway. Switch it off for this valve first.',
 e32_away_invalid: 'Choose a temperature between {away_range}, or leave it empty for the house away temperature.',
 presence_entity_invalid: 'Choose a person, group, zone or switch that exists.',
 notification_kinds_needed: 'Choose at least one message, or switch notifications off.',
 // 1.4.2: one role per valve (HA-SETDEV's check, on the field setpoint_entity), the recipients and the advice button.
 device_two_roles: 'You set the room with a device, or the Hub drives it as a valve. Choose one of the two.',
 notification_person_invalid: 'Choose one of the people in the list.',
 advice_changed: 'The advice changed in the meantime. Reload the page.',
 advice_unavailable: 'There is no advice to use for this room right now. Reload the page.',
 // 1.4.4: Learn again (e32_learned.relearn_action).
 relearn_update_required: 'This Hub software cannot start learning again on request. Update the Hub first (Settings → Updates → Emthera Hub Software).',
 relearn_no_free_session: 'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.',
 relearn_failed: 'The Hub did not clear what it learned. Check the connection and try again.'};

const NEW = 'new-room';
// A room's state: its word, the label's tone (orange heats, amber heats along, grey off) and its one-line explanation
// (as the week planner's).
const STATES = {active: ['On', 'heat', 'On: the room heats as set.', 'fire'],
 follow: ['Heat along only', 'along', 'This applies when the Hub controls the boiler. Heat along only: the valves open up to the target temperature. The room asks for heat itself only below 8 °C and otherwise warms along with other rooms.', 'thermometer'],
 inactive: ['Off', 'rest', 'This applies when the Hub controls the boiler. Off: the room asks for heat only below 8 °C.', 'close']};
const WATCHING_HELP = {follow: 'With Heat along only, the room keeps its target. It warms along once the Hub controls the boiler.', inactive: 'The room is switched off.'};
// What comes after Off until (the model's ``after``; 'program': the program decides), in the room card's words.
const OFF_UNTIL = {active: 'Off until {moment}. Then the room follows its program.', follow: 'Off until {moment}, then heating along again'};
const offUntil = (kit, hass, t, moment, after) => t(OFF_UNTIL[after] || OFF_UNTIL.active, {moment: kit.time.moment(hass, moment)});
// What a room that is Off returns to as the screen shows it: the stored one while it is Off, else the state it is
// switched off from (the E32 remembers Heat along only).
const afterOf = (model, values) => (model.after === 'program' ? 'program' : model.state === 'inactive' ? model.after || 'active' : values.state === 'inactive' && model.state === 'follow' ? 'follow' : 'active');
const EMITTERS = {radiator: ['Radiators', 'radiator'], floor: ['Floor heating', 'floor']};
const WARM_UP = {house: 'As the house', on: 'On', off: 'Off'};
const KIND_SHORT = {window: 'window open', cold: 'too cold', sensor: 'sensor silent', battery: 'battery low'};
// The next reset time on the room card's words (room-status-card.js RESET, word for word).
const RESET = ['Resets at {time} to {value}', 'At {time} to {value}'];
const REASON = 'component.emthera.entity.sensor.room_reason.state_attributes.';
// The sections of a room's screen, in the plan's order (HA-INSTELPANEEL-FASE2.nl.md 3.1): [key, title, icon].
const FOLDS = [['general', 'General', 'thermostat'], ['temperature', 'Temperature', 'thermometer'], ['week', 'Week program', 'calendar'],
 ['contacts', 'Windows and doors', 'window'], ['valves', 'Radiator valves', 'radiator'], ['persons', 'People', 'account'],
 ['notifications', 'Notifications for this room', 'bell'], ['limits', 'Temperature limits', 'limits'], ['learning', 'Learning', 'clock']];
// The values of a room's screen (save keys, CONTRACT-1.4.1 §1); the planner saves the program, reset times and Smart warm-up.
const PLAIN = ['name', 'state', 'emitter', 'sources', 'setpoint_entity', 'fallback_temperature', 'inactive_until', 'standard_program', 'highest_to_sixty'];

/* ---- small helpers ---- */
const copy = v => JSON.parse(JSON.stringify(v));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const num = v => (typeof v === 'number' && Number.isFinite(v) ? v : typeof v === 'string' && v.trim() !== '' && Number.isFinite(Number(v)) ? Number(v) : null);
// A value the E32 keeps in °C (a reset value, what was written to the setting device) in the house's unit (model.unit).
const inUnit = (celsius, unit) => (unit === '°F' ? Math.round((celsius * 9 / 5 + 32) * 10) / 10 : celsius);
// The age of a reading in words: just now, 4 min ago, 2 h ago.
const age = (st, t) => {
 const at = Date.parse(st?.last_reported || st?.last_updated || '');
 if (Number.isNaN(at)) return '';
 const minutes = Math.floor((Date.now() - at) / 60000);
 return minutes < 1 ? t('just now') : minutes < 120 ? t('{n} min ago', {n: minutes}) : t('{n} h ago', {n: Math.floor(minutes / 60)});
};
const nameOf = (hass, eid, choices) => choices?.find(c => c.entity_id === eid)?.name || hass?.states?.[eid]?.attributes?.friendly_name || eid;
const names = list => Object.fromEntries((list || []).map(c => [c.entity_id, c.name]));
// Days as the week planner writes them: Mon–Fri, Sat, Sun; Every day (the kit's day names in Home Assistant's language).
function dayText(days, kit, hass, t) {
 const short = kit.time.weekdays(hass), sorted = [...new Set(days)].sort((a, b) => a - b);
 if (sorted.length === 7) return t('Every day');
 const runs = [];
 for (const d of sorted) { const last = runs[runs.length - 1]; if (last && last[1] === d - 1) last[1] = d; else runs.push([d, d]); }
 return runs.map(([a, b]) => (a === b ? short[a] : b === a + 1 ? `${short[a]}, ${short[b]}` : `${short[a]}–${short[b]}`)).join(', ');
}
// The room's Reason sensor: on the room thermostat's device, the sensor with a sentence (room_overview.py).
const reasonCache = new WeakMap();
function reasonOf(hass, room) {
 if (room.entities?.reason) return room.entities.reason;
 const all = hass?.entities, climate = room.entities?.climate;
 if (!all || !climate) return null;
 let found = reasonCache.get(all);
 if (!found) reasonCache.set(all, found = new Map());
 if (!found.has(climate)) {
  const device = all[climate]?.device_id;
  found.set(climate, device ? Object.values(all).find(e => e.device_id === device && e.entity_id.startsWith('sensor.') && hass.states?.[e.entity_id]?.attributes?.line !== undefined)?.entity_id || null : null);
 }
 return found.get(climate);
}
// What the room does now, in the integration's own words (Home Assistant translates the Reason sensor's sentence).
function doing(kit, hass, st) {
 if (!st) return '';
 const a = st.attributes || {}, v = a.values && typeof a.values === 'object' ? a.values : {};
 const fixed = x => (num(x) == null ? '–' : kit.number(num(x), hass, 1, 1));
 const values = {contact: typeof v.contact === 'string' ? v.contact : '', since: kit.time.moment(hass, v.since), time: kit.time.moment(hass, v.time),
  until: kit.time.moment(hass, v.until), temperature: fixed(v.temperature), target: num(v.target) == null ? '–' : kit.number(num(v.target), hass)};
 let line = '';
 try { line = typeof a.line === 'string' ? hass?.localize?.(REASON + 'filled.state.' + a.line, values) || hass?.localize?.(REASON + 'line.state.' + a.line, values) || '' : ''; } catch (e) { line = ''; }
 if (line) return line;
 try { const text = hass?.formatEntityState?.(st); return text && text !== st.state ? text : ''; } catch (e) { return ''; }
}
// "Resets at 22:00 to 14 °C" / "At 23:00 to Heat along only": the room thermostat's next reset time, as the room card says it.
function resetLine(kit, hass, climate, t, unit = '°C') {
 const a = hass?.states?.[climate]?.attributes || {}, v = a.next_reset_value, time = kit.time.moment(hass, a.next_reset);
 if (!time) return '';
 if (STATES[v]) return t(RESET[1], {time, value: t(STATES[v][0])});
 const degree = num(v);
 return degree == null ? '' : t(RESET[0], {time, value: kit.degrees(inUnit(degree, unit), unit, hass)});
}
const measured = (hass, entities) => {
 const c = hass?.states?.[entities?.climate], s = hass?.states?.[entities?.temperature];
 return num(c?.attributes?.current_temperature) ?? num(s?.state);
};
// A room as a card on the list, the glance and the side list: temperature large, target, state label, what it does now.
function card(ctx, room, {compact, current} = {}) {
 const {kit, t} = ctx, route = '#room/' + encodeURIComponent(room.id), wrap = kit.h('div', {class: 'rr-card', 'data-live': '', 'data-room': room.id});
 wrap._live = hass => {
  const now = measured(hass, room.entities), target = num(hass?.states?.[room.entities?.climate]?.attributes?.temperature), unit = ctx.model?.unit || '°C';
  const [word, tone, , icon] = STATES[room.state] || STATES.active;
  const reason = doing(kit, hass, hass?.states?.[reasonOf(hass, room)]);
  // The Reason sensor says "Off until 17:00. Then …" in the same words: say it once.
  const until0 = room.state === 'inactive' && room.inactive_until ? offUntil(kit, hass, t, room.inactive_until, room.after) : '';
  const until = until0 && until0 !== reason ? until0 : '';
  const lines = compact ? [] : [reason || (now == null ? t('No temperature yet') : ''), until, resetLine(kit, hass, room.entities?.climate, t, unit)];
  wrap.replaceChildren(kit.roomCard({name: room.name, compact, current, route, emitter: EMITTERS[room.emitter]?.[1] || 'radiator',
   onClick: e => { e.preventDefault(); ctx.navigate(route); }, temperature: now == null ? null : kit.number(now, hass, 1, 1),
   unit, target: target != null && room.state !== 'inactive' ? '→ ' + kit.degrees(target, unit, hass) : null,
   state: {text: t(word), tone, icon}, lines}));
 };
 wrap._live(ctx.hass);
 return wrap;
}

/* ---- the screens ---- */
function roomList(ctx) {
 const {kit, t, model} = ctx, {h} = kit;
 const add = !ctx.readOnly && model.can_add ? kit.button(t('Room'), () => ctx.navigate('#rooms/' + NEW), 'filled', {icon: 'plus', 'aria-label': t('Add room'), 'data-add-room': ''}) : null;
 if (!model.rooms.length) return h('div', {class: 'rr-page ot-card'}, kit.empty({icon: 'thermostat', text: t('No rooms yet. Add your first room.'), action: add}));
 return h('div', {class: 'rr-page'},
  h('div', {class: 'rr-toolbar'}, h('p', {class: 'help', text: model.rooms.length === 1 ? t('1 room') : t('{n} rooms', {n: model.rooms.length})}), add),
  h('div', {class: 'rr-cards'}, ...model.rooms.map(room => card(ctx, room))),
  !model.can_add && !ctx.readOnly ? h('p', {class: 'help rr-full', text: t('The Hub holds at most {max} rooms. Remove a room first.', {max: model.max_rooms})}) : null,
  // HA-AWAY-4C: the requirement, as a quiet note (never a refusal): the Hub says no active room has a thermometer it reads itself.
  model.own_rooms === 0 ? h('div', {class: 'rr-own', 'data-own-room-note': ''}, kit.notice(t('No room that asks for heat has a thermometer the Hub reads itself. Give one of these rooms such a thermometer, preferably the living room.'), 'info'), h('p', {class: 'help', 'data-own-room-more': '', text: t('If Home Assistant drops out, your week program carries on.') + ' ' + t('After a while without a reading the Hub asks no heat for these rooms.')})) : null);
}
// The open sections of each room, kept per viewer (and in memory when the browser keeps nothing).
const opened = new Map();
function summaries(ctx) {
 const {kit, t, model: m, values: v, hass} = ctx, unit = m.unit || '°C', out = {};
 const state = v.state === 'inactive' && v.inactive_until ? offUntil(kit, hass, t, v.inactive_until, afterOf(m, v)).replace(/\.$/, '') : t(STATES[v.state]?.[0] || 'On');
 out.general = `${state} · ${t(EMITTERS[v.emitter]?.[0] || 'Radiators')}`;
 const now = measured(hass, m.entities);
 out.temperature = [now == null ? t('No temperature yet') : t('{temperature} now', {temperature: kit.degrees(now, unit, hass)}),
  (v.sources || []).length === 1 ? t('1 source') : t('{n} sources', {n: (v.sources || []).length}),
  v.setpoint_entity ? t('set with {name}', {name: nameOf(hass, v.setpoint_entity)}) : ''].filter(Boolean).join(' · ');
 // The week program, its reset times and Smart warm-up are read values (live, 1.4.2 P1): the planner saves them.
 const live = m.live || {}, groups = live.program || [];
 out.week = [groups.length ? groups.slice(0, 2).map(g => `${dayText(g.days, kit, hass, t)} ${g.points.map(([at]) => kit.time.format(hass, at)).join(', ')}`).join(' · ')
  : t('No week program'), (live.resets || []).length ? `${t('Reset times')}: ${live.resets.length}` : '',
  live.smart_warm_up ? `${t('Smart warm-up')}: ${t(WARM_UP[live.smart_warm_up] || 'As the house')}` : ''].filter(Boolean).join(' · ');
 const c = v.contacts;
 if (c) out.contacts = c.windows.length || c.doors.length ? [t('Windows: {n}', {n: c.windows.length}), t('doors: {n}', {n: c.doors.length})].join(' · ') : t('No window or door contacts');
 const rv = v.radiator_valves, its = rv?.list.length, all = its + (live.zigbee?.valves.length || 0);
 if (rv) out.valves = all ? [all === 1 ? t('1 valve') : t('{n} valves', {n: all}),
  its && typeof rv.control === 'boolean' ? `${t('Valve control')}: ${t(rv.control ? 'On' : 'Off')}` : ''].filter(Boolean).join(' · ') : t('No radiator valves');
 else if (live.radiator_valves_error) out.valves = t('Could not be read');
 const p = v.persons;
 if (p) out.persons = p.entity_ids.length ? p.entity_ids.map(e => nameOf(hass, e, m.persons.choices)).join(', ') : t('Follows the house');
 const n = v.notifications;
 if (n) out.notifications = n.on ? [`${t('On')}: ${n.kinds.map(k => t(KIND_SHORT[k] || k)).join(', ')}`, !('recipients' in n) ? ''
  : n.recipients == null ? t('Everyone with a phone') : n.recipients.map(id => (live.notifications?.people || []).find(p => p.person === id)?.name || id).join(', ')]
  .filter(Boolean).join(' · ') : t('Off');
 if (v.minimum_temperature != null) out.limits = `${kit.number(v.minimum_temperature, hass)}–${kit.degrees(v.maximum_temperature, unit, hass)}`;
 out.learning = t('Learn again after a change to the radiators or the floor heating');
 return out;
}
// A manifold's name as the Hub says it (floor.js nameOf): its own, else "Manifold", "Manifold 2" by its place in the list.
const manifoldName = (t, c, i) => (typeof c?.name === 'string' && c.name.trim() ? c.name : i > 0 ? t('Manifold {n}', {n: i + 1}) : t('Manifold'));
// Ronde 7 (W3), ronde 8 (Z2 to Z5): the manifold of which this is the last room ({c, i}), or null (another room stays on it, the room is
// on none, or the Hub gave no answer about its manifolds: then nothing is promised).
const manifoldPart = () => window.OpenThermostatSettingsParts?.heating_manifold;
function lastOn(m) {
 const choice = m.live?.manifolds;
 if (!manifoldPart() || !choice || choice.unreadable || !Array.isArray(choice.list)) return null;
 const i = choice.list.findIndex(c => (c?.rooms || []).includes(m.id)), c = choice.list[i];
 return !c || c.rooms.length > 1 ? null : {c, i};
}
// The Hub's sentence before the last room leaves its manifold (the manifolds' part puts it together: the pump, V13), or ''.
const lastRoomWords = (t, m) => { const last = lastOn(m); return last ? manifoldPart().lastRoom(t, last.c, last.i) : ''; };
// V16 (7): above Save, when this room is the last one on its manifold.
const lastRoomSaveWords = (t, m) => { const last = lastOn(m); return last ? manifoldPart().lastRoomSave(t, last.c, last.i) : ''; };
// V13: the Hub's sentence before a room that is not the last one leaves manifold 'Beneden' (the name between quotes, Z5).
const leaveWords = (t, c, i) => t('When you save, this room leaves {what}.', {what: manifoldPart().what(t, c, i)});
// The room's manifold from the Hub's answer ({c, i}), or null.
const onManifold = m => { const list = m.live?.manifolds?.list || [], i = list.findIndex(c => (c?.rooms || []).includes(m.id)); return i < 0 ? null : {c: list[i], i}; };
// The slot of ronde 8 (V2): after a save that named that manifold, the message that it is removed, with the full sentence of its plug.
const goneWords = (t, m) => { const last = lastOn(m); return last ? [manifoldPart().gone(t, last.c, last.i)] : null; };
// V16 (9): after removing a room that took its manifold along: first that the room is removed, then the manifold.
// (manifold-refusals.json room_remove: confirm, its question being the window's title; done)
const roomGoneWords = (t, m) => { const words = goneWords(t, m); return words ? [t('\'{name}\' is removed.', {name: m.name}), ...words] : null; };
// S1, X7 (ronde 8): the manifold is written with the place the screen showed (``manifold_from``, '' none); a manifold the screen said is
// then removed is named with the version the screen read (``manifolds_gone``). Never more: a room touched without a choice writes nothing (S4).
function withManifolds(out, m, v) {
 const choice = m.live?.manifolds, last = lastOn(m);
 if (!choice || choice.unreadable) return out;
 if ('manifold' in out) out.manifold_from = choice.current || '';
 if (last && ((m.emitter === 'floor' && v.emitter !== 'floor') || ('manifold' in out && out.manifold !== last.c.id))) out.manifolds_gone = {version: choice.version, ids: [last.c.id]};
 return out;
}
// S6 (ronde 8): a new room that was stored keeps the sections that were open on its screen.
function carryFolds(from, to) {
 const memory = window.OpenThermostatSettingsKit?.memory, was = memory?.('room-folds:' + from).get() || opened.get(from) || (from === NEW ? {general: true, temperature: true} : null);
 if (!was || !to || from === to) return;
 opened.set(to, {...was}); memory?.('room-folds:' + to).set({...was});
}
// V14: a yellow line that says what a save leaves or removes is the permission: once a change makes it appear, it comes into view whole,
// above the bar "You have changed something" (the bar's height as its scroll-margin), without moving the focus from the choice.
const intoView = el => requestAnimationFrame(() => requestAnimationFrame(() => {
 if (!el?.isConnected) return;
 const bar = el.getRootNode().querySelector?.('.savebar:not([data-state="idle"])');
 el.style.scrollMarginBottom = (bar ? bar.offsetHeight + 24 : 16) + 'px';
 el.scrollIntoView({block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
}));
// H3: "Which manifold?" (the Hub's floor.js block): "Without a smart manifold" and the manifolds, the other rooms of the chosen one, the way
// to the manifolds, and before the save what leaving one does (the Hub removes a manifold whose last room leaves; this only says it first).
function whichManifold(ctx, choice) {
 const {kit, t, values: v, model: m} = ctx, {h} = kit;
 if (choice.unreadable) return [kit.notice(t('The manifolds could not be loaded. Reload the page.'), 'warning')];
 const name = (c, i) => manifoldName(t, c, i);
 const list = choice.list || [], also = h('p', {class: 'help', 'data-floor-also': ''}), leaving = h('div', {'data-floor-leaving': ''});
 const paint = (target, changed) => {
  const chosen = list.find(c => c.id === target), rest = (chosen?.rooms || []).filter(r => r !== m.id).map(r => chosen.room_names?.[r] || r);
  also.textContent = rest.length ? t('Also on this manifold: {rooms}', {rooms: rest.join(', ')}) : ''; also.hidden = !rest.length;
  const i = list.findIndex(c => c.id === choice.current), now = list[i], gone = now && now.rooms.length <= 1 && now.rooms.includes(m.id);
  // Z2 (ronde 8): the last room leaving says the Hub's sentence of the removal and what the pump of this manifold does (V13)
  // V13: a room that is not the last one: the Hub's sentence, the name between quotes
  const words = now && target !== now.id ? (gone && lastRoomSaveWords(t, m)) || leaveWords(t, now, i) : '';
  leaving.replaceChildren(...(words ? [kit.notice(words, 'warning')] : []));
  if (changed && words) intoView(leaving.firstChild);
 };
 // S5 (ronde 8): a choice the Hub no longer has (the screen read again after a refusal) shows where the Hub has the room
 if (v.manifold && !list.some(c => c.id === v.manifold)) v.manifold = choice.current || '';
 const field = ctx.field('select', 'manifold', {label: t('Which manifold?'), options: [{value: '', label: t('Without a smart manifold')}, ...list.map((c, i) => ({value: c.id, label: name(c, i)}))],
  onChange: target => paint(target, true)});
 paint(v.manifold ?? choice.current);
 const setup = h('a', {class: 'help', href: '#heating/manifold', 'data-floor-setup': '', on: {click: e => { e.preventDefault(); ctx.navigate('#heating/manifold'); }}, text: t('Set up the manifold')});
 return [field, also, setup, leaving];
}
function roomPage(ctx) {
 const {kit, t, model: m, values: v, lang} = ctx, {h} = kit, isNew = ctx.item === NEW, unit = m.unit || '°C';
 if (isNew && m.full) return h('div', {}, kit.notice(t('The Hub holds at most {max} rooms. Remove a room first.', {max: m.max_rooms}), 'warning'));
 const memory = kit.memory('room-folds:' + (m.id || NEW)), remembered = memory.get() || opened.get(m.id || NEW) || (isNew ? {general: true, temperature: true} : {});
 const keep = (key, on) => { remembered[key] = on; opened.set(m.id || NEW, remembered); memory.set(remembered); };
 const sum = summaries(ctx), made = {};
 const fold = (key, ...children) => {
  const [, title, icon] = FOLDS.find(f => f[0] === key);
  return made[key] = kit.fold({key, title: t(title), icon, summary: sum[key], open: !!remembered[key], onToggle: on => keep(key, on), data: {section: key}}, ...children);
 };
 // 1. General
 const until = ctx.field('moment', 'inactive_until', {label: t('Off until (optional)'), optional: true,
  help: t('After this moment the room follows its program. Empty: off until you or its program turns it on.')});
 until.hidden = v.state !== 'inactive';
 // Watching along (the model's ``watching``): the Hub's own helps.
 const states = (m.states || ['active', 'inactive']).map(s => ({value: s, label: t(STATES[s][0]), tone: STATES[s][1],
  help: m.watching ? (WATCHING_HELP[s] ? t(WATCHING_HELP[s]) : null) : t(STATES[s][2])}));
 // The temperature without a week program: on Heat along only it is "Heat along up to" in General, right under the state
 // (plan 3.3, one field, not two); otherwise in Temperature. It moves with the state you choose.
 const fixed = h('div', {class: 'rr-fixed', 'data-fixed': ''}), inGeneral = h('div', {class: 'rr-slot'}), inTemperature = h('div', {class: 'rr-slot'});
 const placeFixed = () => { const follow = v.state === 'follow'; fixed.replaceChildren(...fixedBlock(ctx, follow)); (follow ? inGeneral : inTemperature).append(fixed); };
 const hint = h('div', {class: 'rr-hint', 'data-hint': ''});
 // F-2a (G9, G10): under Heating type, what leaving a manifold does, before the save (the Hub's own sentence). 1.4.13 (H3): on a Hub with
 // the manifolds' form, "Which manifold?" from the Hub's answer (live.manifolds); a Hub without it: its manifold read only, or one line.
 const floorNote = h('div', {class: 'rr-floor', 'data-floor': ''});
 const drawFloor = changed => {
  const kids = [], f = m.floor, choice = m.live?.manifolds;
  if (choice && v.emitter === 'floor') kids.push(...whichManifold(ctx, choice));
  else if (f && v.emitter === 'floor') {
   kids.push(f.manifold ? h('p', {class: 'help', 'data-floor-manifold': ''}, t('Manifold {name}: {facts}', {name: f.manifold.name,
     facts: [f.manifold.smart ? t('Smart') : '', f.manifold.in_use ? t('in use') : t('not yet mounted')].filter(Boolean).join(', ')}))
    : h('p', {class: 'help', 'data-floor-update': ''}, t('Update the Hub to choose the manifold here.')));
  }
  // Z2 (ronde 8): on a Hub with the manifolds' form the last room says the Hub's sentence of the removal; else the Hub's sentence of before
  const on = choice && !choice.unreadable && manifoldPart() ? onManifold(m) : null;
  const leaves = (choice && lastRoomSaveWords(t, m)) || (on ? leaveWords(t, on.c, on.i) : m.leaves);
  const line = (f || choice) && m.emitter === 'floor' && v.emitter !== 'floor' && leaves ? kit.notice(leaves, 'warning') : null;
  if (line) kids.push(h('div', {'data-leaves': ''}, line));
  floorNote.replaceChildren(...kids);
  if (changed === true && line) intoView(line);
 };
 drawFloor();
 const drawHint = () => hint.replaceChildren(...(valveHint(m, v) ? [kit.notice(t('With On, this valve regulates on its own sensor and often closes before the room is warm; consider valve control with a separate thermometer instead.'), 'info')] : []));
 const parts = [fold('general',
  ctx.field('text', 'name', {label: t('Room name'), maxlength: 40, required: true,
   more: t('The name you see in Home Assistant and on the Hub. Up to 40 letters (fewer with accents or emoji); renaming keeps the room and its history.')}),
  ctx.field('segmented', 'state', {label: t('State'), options: states, onChange: s => { until.hidden = s !== 'inactive'; placeFixed(); drawHint(); }}),
  until, inGeneral,
  ctx.field('segmented', 'emitter', {label: t('Heating type'), options: Object.entries(EMITTERS).map(([value, [label, icon]]) => ({value, label: t(label), icon})),
   onChange: e => { drawFloor(true); },
   more: t('Radiators or floor heating. Floor heating warms up slowly.')}),
  floorNote)];
 // 2. Temperature
 parts.push(fold('temperature',
  ctx.field(sourcesField(ctx), 'sources', {label: t('Temperature sources'), help: t('The first one with a fresh value is used; the others are backups.'),
   more: t('The first one with a fresh value is used; the others are backups. With one source: if it fails, the room stops asking for heat after 30 minutes. A second source, for example a Bluetooth sensor, covers that.')}),
  ctx.field('entity', 'setpoint_entity', {label: t('Set with (optional)'), domains: ['climate', 'input_number', 'number'], placeholder: t('Search by name'),
   filter: (st, eid) => !(m.own || []).includes(eid), help: t('A thermostat or valve you set the room with.'), onChange: drawHint,
   more: t('A thermostat or radiator valve (for example a tado or TV02), or a number with a target, to set the room with. Home Assistant keeps it at the room\'s temperature; turning it changes the room (until the next switch time with a week program, for good without one). Turn off the device\'s own schedule (manual mode), otherwise it changes the temperature by itself.')}),
  hint, isNew ? null : settingLine(ctx), inTemperature));
 placeFixed(); drawHint();
 // 3. Week program: the planner itself (WEEK-V2: the program, the reset times and Smart warm-up live in it).
 parts.push(fold('week', isNew ? ctx.field('toggle', 'standard_program', {label: t('Start with the standard week program'),
  more: t('“Workdays and weekend”: 20 °C by day, 18 °C while away on workdays, 16 °C at night. You change it afterwards in the week planner. Off: the room keeps its temperature without a week program.')})
  : planner(ctx)));
 // 4.–8. Windows and doors, radiator valves, persons, notifications, limits: each only where this firmware has it.
 if (!isNew && m.contacts) parts.push(fold('contacts', ctx.field(contactsField(ctx), 'contacts', {})));
 if (!isNew && m.radiator_valves) parts.push(fold('valves', ctx.field(valvesField(ctx), 'radiator_valves', {})));
 // P12: the valve record could not be read now: the block stays, says why and offers a new read (HA-DEVICES' key).
 else if (!isNew && m.features?.radiator_valves !== false && m.live?.radiator_valves_error) parts.push(fold('valves',
  kit.notice(m.live.radiator_valves_error === 'controller_no_own_password' ? ctx.errorText('e32_no_own_password')
    : t('The radiator valves could not be read. Reload.', {error: m.live.radiator_valves_error}), 'warning',
   kit.button(t('Reload'), () => ctx.reload(), 'text', {'data-reload-valves': ''}))));
 if (!isNew && m.persons) parts.push(fold('persons', ctx.field(personsField(ctx), 'persons', {})));
 if (!isNew && m.notifications) parts.push(fold('notifications', ctx.field(notificationsField(ctx), 'notifications', {})));
 if (v.minimum_temperature != null) {
  const range = {unit, step: unit === '°F' ? 1 : 0.5, min: m.limits?.lowest ?? (unit === '°F' ? 41 : 5), max: m.limits?.highest ?? (unit === '°F' ? 95 : 35)};
  parts.push(fold('limits', h('p', {class: 'help rr-why', text: t('The target temperature, the temperature without a week program and the program stay within these limits.')}),
   ctx.field('stepper', 'minimum_temperature', {label: t('Lowest room temperature'), ...range}),
   ctx.field('stepper', 'maximum_temperature', {label: t('Highest room temperature'), ...range})));
 }
 // 10. Learning (1.4.4): Learn again, only on firmware that offers it (the plan's feature relearn), for an administrator.
 if (!isNew && !ctx.readOnly && m.features?.relearn) parts.push(fold('learning', relearnBlock(ctx)));
 // 9. Remove room, at the bottom, after the question.
 if (!isNew && !ctx.readOnly) parts.push(h('div', {class: 'rr-remove'}, kit.button(t('Remove room'), () => ctx.act(lastOn(m) ? {remove: true, manifolds_gone: {version: m.live.manifolds.version, ids: [lastOn(m).c.id]}} : {remove: true}, {
  title: t('Remove {name}?', {name: m.name}),
  text: [t('The Hub forgets this room and its week program. The room also disappears in Home Assistant. This cannot be undone.'), lastRoomWords(t, m)].filter(Boolean),
  confirm: t('Remove room'), danger: true, done: roomGoneWords(t, m)}), 'danger', {icon: 'close', 'data-remove-room': ''})));
 // The status line: what the room does now (the only line that moves).
 const status = h('div', {class: 'rr-status', 'data-live': ''});
 status._live = hass => {
  const text = doing(kit, hass, hass?.states?.[reasonOf(hass, m)]);
  const tone = STATES[m.state]?.[1] || 'rest';
  status.replaceChildren(...(text ? [kit.statusLine(text, tone)] : []));
 };
 if (!isNew) status._live(ctx.hass);
 const page = h('div', {class: 'rr-room'}, status, ...parts);
 // Every field change updates its section's summary line.
 page.addEventListener('input', () => queueMicrotask(() => { const s = summaries(ctx); for (const [k, el] of Object.entries(made)) el.setSummary?.(s[k]); }));
 page.addEventListener('click', () => queueMicrotask(() => { const s = summaries(ctx); for (const [k, el] of Object.entries(made)) el.setSummary?.(s[k]); }));
 page.addEventListener('change', () => queueMicrotask(() => { const s = summaries(ctx); for (const [k, el] of Object.entries(made)) el.setSummary?.(s[k]); }));
 return page;
}
// A radiator valve as the setting device of a room that is On (CONTRACT-1.4.2 §2 setting_device_hint): said while you
// choose (the climate entities that are valves, live.valve_setting_devices), and for the stored choice.
const valveHint = (m, v) => v.state === 'active' && !!v.setpoint_entity && ((m.live?.valve_setting_devices || []).includes(v.setpoint_entity)
 || (m.live?.setting_device_hint === 'valve_on_active' && v.setpoint_entity === m.setpoint_entity && m.state === 'active'));
// Where the room's target comes from now, in the room card's words (live.target_source; plan 3.3).
function sourceLine(ctx) {
 const {kit, t, model: m, hass} = ctx, s = m.live?.target_source;
 if (!s || ctx.item === NEW) return null;
 const temperature = kit.degrees(num(s.temperature), m.unit || '°C', hass), time = s.until ? kit.time.moment(hass, s.until) : '';
 const words = {
  program: time ? ['Now {temperature} from the week program, until {time}', {temperature, time}] : ['Now {temperature} from the week program', {temperature}],
  fixed: ['Now {temperature}: the temperature without a week program', {temperature}],
  manual: time ? ['Temporarily {temperature} until {time}', {temperature, time}] : ['Temporarily {temperature}', {temperature}],
  reset: s.reset_time ? ['Now {temperature} from the reset time of {time}', {temperature, time: kit.time.format(hass, s.reset_time)}] : ['Now {temperature} from a reset time', {temperature}],
  summer: ['{temperature}: summer mode', {temperature}], window: ['{temperature}: a window or door is open', {temperature}],
  boost: time ? ['Boost until {time}', {time}] : ['Boost active', {}]}[s.source];
 return words && (temperature || s.source === 'boost') ? kit.h('p', {class: 'help rr-source', 'data-target-source': s.source, text: kit.together(t(...words))}) : null;
}
// HA-ADVICE's sentence beside the field (live.advice: heat along or a fixed temperature), its "More" and "Use 18 °C".
function adviceBlock(ctx) {
 const {kit, t, model: m} = ctx, a = m.live?.advice, lang = kit.langOf(ctx.hass), unit = m.unit || '°C';
 const text = a && (a['text_' + lang] || a.text_en);
 if (!text || ctx.item === NEW) return null;
 const more = a['more_' + lang] || a.more_en, target = num(a.target_c), error = kit.h('div', {class: 'rr-advice-error'});
 // The room model's plain sentence (live.model: how fast it cools and warms) goes under "More" with the assumptions.
 const model = m.live?.model?.['sentence_' + lang] || m.live?.model?.sentence_en;
 const box = kit.h('div', {class: 'rr-advice', 'data-advice': ''}, kit.h('p', {class: 'help', text: kit.together(text)}), reachLine(ctx),
  more || model ? kit.more([more, model].filter(Boolean).join(' '), lang) : null);
 if (target == null || ctx.readOnly) return box;
 const use = kit.button(t('Use {temperature}', {temperature: kit.degrees(inUnit(target, unit), unit, ctx.hass)}), async () => {
  use.disabled = true; error.replaceChildren();
  // A routine plan write of HA-ADVICE (the self-tuning does not restart); then the screen reads the room again.
  try { await ctx.action('adopt_advice', {temperature: target}); ctx.reload(); }
  catch (err) { use.disabled = false; error.replaceChildren(kit.inlineError(err?.text || ctx.errorText(err?.code || 'unknown'))); }
 }, 'text', {'data-adopt': ''});
 box.append(use, error);
 return box;
}
// 1.4.4 (plan 2.3): Learn again for this room. The plan's question first; then the E32 clears what it learned for the room
// (settings/action relearn) and the block says so; a refusal stays under the button.
function relearnBlock(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit, said = h('div', {class: 'rr-relearn-said', 'data-relearn-said': ''});
 const go = kit.button(t('Learn again'), async () => {
  const name = m.name || m.id;
  if (!(await kit.confirm(go.getRootNode(), {title: t('Clear what the Hub learned for {name}?', {name}), text: t('It learns again by itself; the week program stays.'),
   confirm: t('Learn again'), lang: ctx.lang}))) return;
  go.disabled = true; said.replaceChildren();
  try { await ctx.action('relearn', {room: m.id}); said.replaceChildren(kit.notice(t('Cleared: the Hub starts learning {name} again.', {name}), 'success')); }
  catch (err) { said.replaceChildren(kit.inlineError(err?.text || ctx.errorText(err?.code || 'unknown'))); }
  go.disabled = false;
 }, 'outlined', {'data-relearn': ''});
 return h('div', {class: 'rr-relearn', 'data-relearn-block': ''},
  h('p', {class: 'help', text: t('Clears how fast this room warms up and cools down, its morning check and its free heat. The Hub learns them again by itself; the week program and the settings stay.')}),
  go, said);
}
// HA-ADVICE's heat-along figure (1.4.4, room_advice.reach): how often the room reached its temperature by heating along,
// or which of the 14 days it counts; nothing for a room that follows its week program.
function reachLine(ctx) {
 const {kit, t, model: m, hass} = ctx, a = m.live?.advice, c = num(a?.reach_c), days = num(a?.reach_days), pct = num(a?.reach_pct);
 if (c == null || days == null) return null;
 const unit = m.unit || '°C', temperature = kit.degrees(inUnit(c, unit), unit, hass);
 const text = pct != null ? t('Reaches {temperature} {pct} % of the time ({days} days)', {temperature, pct: kit.number(pct, hass), days: kit.number(days, hass)})
  : t('Still counting: day {n} of {m}', {n: kit.number(days, hass), m: kit.number(14, hass)});
 return kit.h('p', {class: 'help rr-reach', 'data-reach': pct != null ? 'figure' : 'counting', text: kit.together(text)});
}
// The fixed temperature's block: the field (or, on Heat along only with a week program, the sentence and "Use one fixed
// temperature"), the line where the target comes from now, and the advice.
function fixedBlock(ctx, follow) {
 const {kit, t, model: m, values: v} = ctx, {h} = kit, unit = m.unit || '°C';
 const program = ctx.item !== NEW && (m.live?.program || []).length > 0;
 const parts = [];
 if (follow && program) {
  const temperature = kit.degrees(num(v.fallback_temperature), unit, ctx.hass);
  parts.push(h('div', {class: 'field rr-program-note', 'data-field': 'fallback_temperature'}, h('span', {class: 'label', text: t('Heat along up to')}),
   h('p', {class: 'help', text: t('This room follows its week program; the valve gets those temperatures.')}),
   ctx.readOnly ? null : kit.button(t('Use one fixed temperature'), () => ctx.act({remove_program: true, fallback_temperature: v.fallback_temperature}, {
    title: t('Use one fixed temperature?'), confirm: t('Remove the week program'), danger: true,
    text: t('The week program of {name} is removed, and {temperature} becomes its temperature from now on. You can change that temperature here afterwards.', {name: m.name, temperature})}),
   'text', {'data-remove-program': ''})));
 } else {
  parts.push(ctx.field('stepper', 'fallback_temperature', {label: t(follow ? 'Heat along up to' : 'Temperature without a week program'), unit, step: unit === '°F' ? 1 : 0.5,
   min: m.limits?.minimum, max: m.limits?.maximum, help: follow ? t('This is the same setting as the temperature without a week program.') : null,
   more: follow ? null : t('The temperature the room keeps when it has no week program, and while the Hub\'s clock is not set yet. Without a week program a manual change becomes this temperature.')}));
 }
 return [...parts, sourceLine(ctx), adviceBlock(ctx)].filter(Boolean);
}
function settingLine(ctx) {
 const {kit, t, model} = ctx, el = kit.h('p', {class: 'help rr-setting', 'data-live': ''}), unit = model.unit || '°C';
 el._live = hass => {
  const a = hass?.states?.[model.entities?.climate]?.attributes || {};
  if (!model.setpoint_entity || ctx.values.setpoint_entity !== model.setpoint_entity || a.setting_device !== model.setpoint_entity) { el.hidden = true; return; }
  const lines = [];
  if (typeof a.setting_device_written === 'number') lines.push(t('Last written: {temperature} at {time}', {temperature: kit.degrees(inUnit(a.setting_device_written, unit), unit, hass), time: kit.time.moment(hass, a.setting_device_written_at)}));
  if (typeof a.setting_device_knob === 'number') lines.push(t('Last turned on the device: {temperature} at {time}', {temperature: kit.degrees(inUnit(a.setting_device_knob, unit), unit, hass), time: kit.time.moment(hass, a.setting_device_knob_at)}));
  if (!lines.length) lines.push(t('Nothing written to it yet.'));
  // HA-SETDEV (V4): when Home Assistant last set the device to manual (it ran its own schedule).
  if (a.setting_device_set_to_manual) lines.push(t('Set to manual by Home Assistant at {time}', {time: kit.time.moment(hass, a.setting_device_set_to_manual)}));
  // HA-OWN-PROGRAM (1.4.6): the device reports its own program right now (live from its state).
  if (a.setting_device_own_schedule === true) lines.push(t('Running its own program'));
  if (a.setting_device_error) lines.push(String(a.setting_device_error));
  el.hidden = false; el.textContent = kit.together(lines.join(' · '));
 };
 el._live(ctx.hass);
 return el;
}
// The week planner of this one room (CONTRACT-1.4.1 §4): the same element as the dashboard's card, kept per room so a
// redraw of the screen never loses what you changed in it; it saves on its own button. 1.4.2 (P11): a room that is
// removed or added again (same name, same id) gets a new one; the element reads again when the screen opens after
// PLANNER_FRESH_MS (a tablet that stays open) or when the room's program changed elsewhere, never while it holds changes.
const PLANNER_FRESH_MS = 5 * 60000;
const planners = new Map();
const forgetPlanners = id => { for (const key of [...planners.keys()]) if (key.endsWith('/' + id)) planners.delete(key); };
function planner(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit, key = ctx.entry_id + '/' + m.id, program = JSON.stringify([m.live?.program || [], m.live?.schedule_states || '']);
 if (!customElements.get('openthermostat-e32-week')) {
  // The dashboard's Week program view is gone (1.4.1): no link to it, only the plain fact.
  return h('div', {class: 'rr-week'}, kit.notice(t('The week planner is not loaded on this page.'), 'warning'));
 }
 let entry = planners.get(key);
 if (!entry) {
  const el = document.createElement('openthermostat-e32-week');
  entry = {el, dirty: false, loaded: Date.now(), program};
  // 1.4.14: a saved program may give the room another state at once; the screen's own State field is read again.
  el.addEventListener('openthermostat-week-state', () => { entry.saved = true; entry.reload(); });
  el.addEventListener('openthermostat-week-open', e => entry.open(e.detail.route));
  el.addEventListener('openthermostat-week-dirty', e => { entry.dirty = !!e.detail?.dirty; });
  el.setConfig({type: 'custom:openthermostat-e32-week', entry_id: ctx.entry_id, room_id: m.id, embedded: true});
  planners.set(key, entry);
 } else if (!entry.saved && !(entry.dirty || entry.el.dirty === true || entry.el.anyDirty === true)
  && (Date.now() - entry.loaded > PLANNER_FRESH_MS || entry.program !== program)) {
  entry.loaded = Date.now(); entry.program = program;
  if (ctx.hass) entry.el.load?.();  // Home Assistant answers from the plan it holds: no E32 sign-in
 }
 if (entry.saved) Object.assign(entry, {saved: false, program});  // the planner already shows what it saved
 entry.reload = () => ctx.reload();
 entry.open = route => ctx.navigate(route);
 entry.el.hass = ctx.hass;
 ctx.guard(() => (entry.dirty || entry.el.dirty === true || entry.el.anyDirty === true ? {title: t('Leave without saving the week program?'),
  text: t('What you changed in the week program of {name} is lost.', {name: m.name}), confirm: t('Leave'), danger: true} : null));
 const box = h('div', {class: 'rr-week', 'data-live': ''}, entry.el);
 box._live = hass => { entry.el.hass = hass; };
 return box;
}
// The rooms beside an open room on a wide screen: the glance's rooms as small cards, the current one marked.
function nav(ctx) {
 const {kit, t} = ctx, rooms = ctx.overview?.glance?.rooms;
 if (!Array.isArray(rooms)) return null;
 const list = kit.h('div', {class: 'rr-nav'}, kit.h('h2', {class: 'title', text: t('Rooms')}),
  ...rooms.map(room => card({...ctx, model: null}, room, {compact: true, current: room.id === ctx.item})));
 if (!ctx.readOnly) list.append(kit.button(t('Room'), () => ctx.navigate('#rooms/' + NEW), 'outlined', {icon: 'plus', 'aria-label': t('Add room'), 'data-add-room': ''}));
 return list;
}

// The values of a room's screen (the list has none): the 1.4 keys, then the parts of CONTRACT-1.4.1 §1 this firmware has.
function valuesOf(model) {
 if (!('id' in model)) return {};
 const v = Object.fromEntries(PLAIN.filter(k => k in model).map(k => [k, copy(model[k])]));
 if (model.contacts) { const {windows = [], doors = [], window_delay_s = null, door_delay_s = null} = model.contacts; v.contacts = {windows: [...windows], doors: [...doors], window_delay_s, door_delay_s}; }
 if (model.radiator_valves) v.radiator_valves = {list: (model.radiator_valves.list || []).map(valveSave), control: model.radiator_valves.control ?? null};
 if (model.persons) v.persons = {entity_ids: [...(model.persons.entity_ids || [])], away_temperature: model.persons.away_temperature ?? null};
 if (model.notifications) v.notifications = {on: !!model.notifications.on, kinds: [...(model.notifications.kinds || [])],
  ...('recipients' in model.notifications ? {recipients: model.notifications.recipients == null ? null : [...model.notifications.recipients]} : {})};
 if (model.limits && model.limits.minimum != null) { v.minimum_temperature = model.limits.minimum; v.maximum_temperature = model.limits.maximum; }
 // H3: the manifold the room is on ('' none), from the Hub's answer (live: its version is the Hub's, outside the token)
 if (model.live?.manifolds && !model.live.manifolds.unreadable) v.manifold = model.live.manifolds.current || '';
 return v;
}
// Only what differs from the room as shown (a new room: everything), each top key whole.
function changed(values, model) {
 // A new room: what its screen shows; its windows, valves, persons and notifications come once it exists.
 if (model.id === '') return Object.fromEntries(Object.entries(values).filter(([k]) => !['contacts', 'radiator_valves', 'persons', 'notifications'].includes(k)));
 const shown = valuesOf(model);
 return Object.fromEntries(Object.entries(values).filter(([k, x]) => !same(x, shown[k])));
}

// A temperature source on a phone: its name and reading beside the remove button, "Use first" on a row of its own.
const STYLE = `.rr-toolbar{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:-4px 0 var(--ot-s3)}
.rr-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:var(--ot-s3)}.rr-card{display:grid}
.rr-room{display:grid;gap:0}.rr-status{margin:-8px 0 var(--ot-s3)}.rr-status:empty{display:none}
.rr-list,.rr-group{display:grid;gap:var(--ot-s2);max-width:560px}.rr-group>.field{padding:var(--ot-s2) 0;margin:0;border:0}
.rr-group>.field:first-child{padding-top:0}.rr-own{display:grid;gap:var(--ot-s2);padding:var(--ot-s2) 0}.rr-own>.field{padding:0;margin:0;border:0}
.pick .btn{flex:none}.rr-valve .pick-text{gap:4px}.rr-model{max-width:320px;min-height:40px;padding:6px 10px;margin-top:4px}
.rr-list .pick-name{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}.rr-twin{display:grid;justify-items:start;gap:0;margin:-4px 0 0 12px}
.rr-fixed{display:grid}.rr-fixed>.field{padding:var(--ot-s3) 0;margin:0;border:0}.rr-source{margin:-8px 0 0;padding-bottom:var(--ot-s3)}
.rr-advice{display:grid;justify-items:start;gap:4px;padding-bottom:var(--ot-s3)}.rr-reach{font-weight:500}
.rr-advice .ot-more-text{white-space:pre-line}
.rr-relearn{display:grid;justify-items:start;gap:var(--ot-s2);max-width:560px}.rr-relearn-said:empty{display:none}.rr-program-note{display:grid;justify-items:start;gap:4px}
.rr-hint .notice{margin:0 0 var(--ot-s3)}.rr-recipients{margin:0}.rr-floor [data-floor-setup]{display:inline-flex;align-items:center;min-height:44px}
.rr-setting{margin:-8px 0 0;padding-bottom:var(--ot-s3)}.rr-why{padding:var(--ot-s3) 0 0}
.rr-week{padding:var(--ot-s3) 0}.rr-full,.rr-own{margin-top:var(--ot-s3)}.rr-remove{margin-top:var(--ot-s5);display:flex;justify-content:flex-start}
.rr-nav{display:grid;gap:var(--ot-s2)}.rr-nav .title{margin-bottom:var(--ot-s1)}.rr-nav .btn{justify-self:start;margin-top:var(--ot-s1)}
@media(max-width:420px){.rr-cards{grid-template-columns:1fr}}
@media(max-width:520px){.pick[data-source]{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 8px}
.pick[data-source] [data-first]{grid-row:2;grid-column:1;justify-self:start;min-height:44px;margin-left:-12px}}`;

// 1.4.5 (HA-PANEL-145, the module budget): The room's fields (sources, windows and doors, valves, persons, notifications) is its own module (emthera-settings-rooms_fields.js), loaded
// with this one; this section registers once its part is here, with the part's texts and errors, so no screen draws
// before it can. A part that does not load leaves the section unloaded, as a section module that does not load.
const PARTS = ['rooms_fields'];
let sourcesField = null, contactsField = null, valveSave = null, valveKey = null, valvesField = null, personsField = null, notificationsField = null, registered = false;
function register() {
 const parts = PARTS.map(name => window.OpenThermostatSettingsParts?.[name]);
 if (registered || parts.some(part => !part)) return;
 registered = true;
 window.removeEventListener('openthermostat-settings-part', register);
 ({sourcesField, contactsField, valveSave, valveKey, valvesField, personsField, notificationsField} = parts[0]);
 const texts = {nl: Object.assign({}, TEXTS.nl, ...parts.map(part => part.texts.nl))};
 const own = Object.assign({}, ERRORS, ...parts.map(part => part.errors));
 for (const part of parts) part.useErrors?.(own);
 // H3: the room's save writes the manifolds after the room (mf_room__<key>): the sentence of the manifolds' part (Heating and boiler).
 const errors = new Proxy(own, {get: (o, code) => (code in o ? o[code] : typeof code === 'string' ? window.OpenThermostatSettingsParts?.heating_manifold?.roomError(code) ?? undefined : undefined)});
 (window.OpenThermostatSettingsSections ||= []).push(['rooms', {
 title: (model, item) => (item === NEW ? 'New room' : 'Rooms'),
 texts,
 errors,
 cards: true,
 skeleton: 'cards',
 values: valuesOf,
 // Only what differs from the room as shown, with the place of its manifold and the manifold the screen said is removed.
 // 1.4.14 (D): a room that gets floor heating while the highest water is above 60 °C: the Hub's own window as one question with two
 // answers, both save the room ("To 60 °C" also sets the highest water, "Leave it" leaves it).
 confirm: (values, model, ctx) => {
  if (!('highest_to_sixty' in model) || values.emitter !== 'floor' || typeof model.live?.highest_now !== 'number') return null;
  const {t, hass, kit} = ctx, max = kit.degrees(model.live.highest_now, model.unit || '°C', hass);
  return {title: t('Highest water for the floor'), text: [t('This room gets floor heating. The highest water is now {max}.', {max}),
   t('If you choose 60 °C, the Hub asks the boiler for 60 °C at most. That goes for the radiators too.'),
   t('If you leave it, the Hub can ask the boiler for up to {max}. That goes for the floor too.', {max})].map(kit.together),
   confirm: kit.together(t('To 60 °C')), cancel: t('Leave it'), pick: {yes: {highest_to_sixty: true}, no: {highest_to_sixty: false}}};
 },
 toSave: (values, model) => withManifolds(changed(values, model), model, values),
 // ronde 8 (S2): the Hub would remove a manifold nobody named: its one question (the manifolds' part); S6: open sections move along
 wouldGo: (...a) => manifoldPart()?.wouldGo(...a),
 // the slot (V2): a save that named the manifold the screen said is removed says afterwards that it is, and what its plug does now
 done: (values, model, t) => (values.manifolds_gone ? goneWords(t, model) : null),
 moved: carryFolds,
 // After adding: the page of the new room; after removing: the list. Either way that room's planner starts afresh (P11).
 saved: (model, item) => {
  if (model.removed || item === NEW) forgetPlanners(model.id);
  if (item === NEW) carryFolds(NEW, model.id);
  return model.removed ? '#rooms' : item === NEW && model.id ? '#rooms/' + encodeURIComponent(model.id) : null;
 },
 // A value changed elsewhere too, in the words of this section.
 shown: (key, value, t) => {
  if (key === 'state') return t(STATES[value]?.[0] || value);
  if (key === 'emitter') return t(EMITTERS[value]?.[0] || value);
  if (key === 'sources') return (value || []).map(s => s.id).join(', ');
  if (key === 'contacts') return [...(value?.windows || []), ...(value?.doors || [])].join(', ');
  if (key === 'radiator_valves') return (value?.list || []).map(valveKey).join(', ');
  if (key === 'persons') return (value?.entity_ids || []).join(', ');
  if (key === 'notifications') return [t(value?.on ? 'On' : 'Off'), ...(value?.recipients ? [value.recipients.join(', ')] : [])].join(' · ');
  return undefined;
 },
 nav,
 live: (root, hass) => { for (const el of root.querySelectorAll('.page-col [data-live]')) el._live?.(hass); },
 // The style of this section goes last.
 render: ctx => { const el = ctx.item == null ? roomList(ctx) : roomPage(ctx); el.append(ctx.kit.h('style', {text: STYLE})); return el; }
}]);
}
window.addEventListener('openthermostat-settings-part', register);
register();
