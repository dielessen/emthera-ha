/* The section Heating and boiler of the settings panel, on the kit v2 (1.4.1): the list (#heating) and its screens
   #heating/flow (Smart warm-up, weather compensation, water in hard frost), #heating/limits (the water
   temperature limits), #heating/circuits, #heating/care (Comfort and boiler care: a compact list, each setting its own
   small screen inside the page) and #heating/boiler (Boiler settings: allow, change,
   watch, put back, Advanced, stop; every change an action of settings/action, CONTRACT-1.4.1 §3; since 1.4.5 in its own
   module emthera-settings-heating_boiler.js). 1.4.13 (MANIFOLD-HA): on a Hub with the manifolds' form the row "Manifold" replaces
   "Heating circuits"; its screens #heating/manifold and #heating/manifold/<id> are the part emthera-settings-heating_manifold.js
   (the old #heating/circuits stays for a Hub without it, as in 1.4.12, with one line that the Hub must be updated first). Backend
   settings_heating.py; each model names its screen. The words are Configure's and the E32 pages'
   (test/ha-settings-texts.test.cjs); the boiler settings are worded by their key, so the viewer's language applies.
   Design: HA-INSTELPANEEL-FASE2.nl.md, 3.3 and chapter 4. */
const TEXTS = {
 nl: {
  'Smart warm-up and heating curve': 'Slim opwarmen en stooklijn',
  'Learn again: house': 'Opnieuw leren: huis',
  'Learn again': 'Opnieuw leren',
  'Clears what the Hub learned about the whole house: the weather compensation and the water and rhythm of the boiler. It learns them again by itself; the week programs and the settings stay.': 'Wist wat de Hub over het hele huis leerde: de weerafhankelijke regeling en het water en ritme van de ketel. Hij leert ze vanzelf opnieuw; de weekprogramma\'s en de instellingen blijven.',
  'Clear what the Hub learned for the house?': 'Wis wat de Hub voor het huis leerde?',
  'It learns again by itself; the week programs stay.': 'Het leert vanzelf opnieuw; de weekprogramma\'s blijven.',
  'Cleared: the Hub starts learning the house again.': 'Gewist: de Hub begint opnieuw te leren voor het huis.',
  'This Hub software cannot start learning again on request. Update the Hub first (Settings → Updates → Emthera Hub Software).': 'Deze Hub-software kan niet op verzoek opnieuw beginnen met leren. Werk de Hub eerst bij (Instellingen → Updates → Emthera Hub Software).',
  'The Hub did not clear what it learned. Check the connection and try again.': 'De Hub heeft niet gewist wat hij geleerd heeft. Controleer de verbinding en probeer het opnieuw.',
  'Smart warm-up: on': 'Slim opwarmen: aan',
  'Smart warm-up: off': 'Slim opwarmen: uit',
  'Weather compensation: on': 'Weerafhankelijke regeling: aan',
  'Weather compensation: off': 'Weerafhankelijke regeling: uit',
  'At most {high}, lowest automatic (now {now})': 'Hoogstens {high}, laagste automatisch (nu {now})',
  'At most {high}, lowest automatic': 'Hoogstens {high}, laagste automatisch',
  'Water temperature limits': 'Grenzen van de watertemperatuur',
  'Radiator groups and older floor groups': 'Radiatorgroepen en oudere vloergroepen',
  'Manifold': 'Verdeler',
  'Manifold {n}': 'Verdeler {n}',
  'Manifold 2': 'Verdeler 2',
  'New manifold': 'Nieuwe verdeler',
  'Rooms: {rooms}': 'Ruimtes: {rooms}',
  'Highest temperature in the manifold: {n} °C': 'Hoogste temperatuur in de verdeler: {n} °C',
  'In use': 'In gebruik',
  'Not yet mounted': 'Nog niet gemonteerd',
  'The Hub learns the valve': 'De Hub leert de kraan kennen',
  'When the floor\'s pump is off and the boiler heats something else, the Hub closes the valve. Once a day it runs a short test of 7 minutes. What limits the water to your floor stays as it is.': 'Is de pomp van de vloer uit en stookt de ketel voor iets anders, dan sluit de Hub de kraan. Eén keer per dag doet hij een korte proef van 7 minuten. Wat het water naar je vloer begrenst, blijft zoals het is.',
  'The Hub switches off the valve\'s own regulation and keeps it open at its position now. If the valve regulated by itself until now, that changes.': 'De Hub zet de eigen regeling van de kraan uit en houdt hem open op de stand van nu. Regelde de kraan tot nu toe zelf, dan verandert dat.',
  'The valve is now at {n} %. Open it first (at least 40 %); then the Hub can learn it.': 'De kraan staat nu op {n} %. Zet hem eerst open (minstens 40 %); dan kan de Hub hem leren kennen.',
  'Open the valve first (at least 40 %). Then the Hub can learn it.': 'Zet de kraan eerst open (minstens 40 %). Dan kan de Hub hem leren kennen.',
  'Not measured yet. The first test comes when the floor heats calmly.': 'Nog niet gemeten. De eerste proef komt als de vloer rustig stookt.',
  'Test running: the valve stands at {p} % for 7 minutes.': 'Proef bezig: de kraan staat 7 minuten op {p} %.',
  'once': 'Eén keer',
  '{k} times': '{k} keer',
  'less than a minute': 'minder dan een minuut',
  'about 1 minute': 'ongeveer 1 minuut',
  'about {d} minutes': 'ongeveer {d} minuten',
  'Measured {times}. At {step} % the valve makes the water in the manifold {word} cooler, after {delay}.': '{times} gemeten. Op {step} % maakt de kraan het water in de verdeler {word} koeler, na {delay}.',
  'barely': 'nauwelijks',
  'a little': 'iets',
  'clearly': 'duidelijk',
  'much': 'veel',
  'Measured {times}. The water in the manifold shows a change after {delay}.': '{times} gemeten. Het water in de verdeler reageert na {delay}.',
  'Measured {times}.': '{times} gemeten.',
  'Closed: the boiler makes hot water.': 'Dicht: de ketel maakt warm water.',
  'Closed: the boiler heats for other rooms.': 'Dicht: de ketel stookt voor andere ruimtes.',
  'Held open: a room is colder than 10 °C.': 'Open gehouden: een ruimte is kouder dan 10 °C.',
  'The Hub does not close the valve now: it cannot remember it (storage full).': 'De Hub zet de kraan nu niet dicht: hij kan het niet onthouden (opslag vol).',
  'This valve does not seem to change the water. The Hub runs no more tests until you switch it on again.': 'Deze kraan lijkt het water niet te veranderen. De Hub doet geen proeven meer tot je het opnieuw aanzet.',
  'The valve\'s open position is {n} %. That is too little for the floor. Switch it off, open the valve and switch it on again.': 'De open stand van de kraan is {n} %. Dat is te weinig voor de vloer. Zet het uit, zet de kraan open en zet het weer aan.',
  'The valve\'s open position is too little for the floor. Switch it off, open the valve and switch it on again.': 'De open stand van de kraan is te weinig voor de vloer. Zet het uit, zet de kraan open en zet het weer aan.',
  'The valve does not open. The floor may stay cold. Check that the valve is within reach and that its battery is full.': 'De kraan gaat niet open. De vloer kan koud blijven. Kijk of de kraan bereikbaar is en of de batterij vol is.',
  'The valve stays at its open position. Its own regulation is off.': 'De kraan blijft op zijn open stand staan. Zijn eigen regeling staat uit.',
  'Comfort and boiler care': 'Comfort en zorg voor de ketel',
  'Automatic': 'Automatisch',
  'Back to default': 'Standaardwaarde gebruiken',
  '1 setting set by you': '1 instelling door jou ingesteld',
  '{n} settings set by you': '{n} instellingen door jou ingesteld',
  'No boiler selected yet': 'Nog geen ketel gekozen',
  'Your boiler': 'Je ketel',
  'Other EMS boiler': 'Andere EMS-ketel',
  'Other EMS+ boiler': 'Andere EMS+-ketel',
  'Other OpenTherm boiler': 'Andere OpenTherm-ketel',
  'You choose your boiler on the Hub.': 'Je kiest je ketel op de Hub.',
  'Update the Hub to see the boiler you chose on it here.': 'Werk de Hub bij om hier de ketel te zien die je erop koos.',
  'Open the Hub': 'Open de Hub',
  'Boiler settings': 'Ketelinstellingen',
  'Off': 'Uit',
  'On': 'Aan',
  'On · {n} changes today': 'Aan · {n} wijzigingen vandaag',
  'On · a change is running': 'Aan · er loopt een wijziging',
  'Check the boiler': 'Controleer de ketel',
  'Smart warm-up': 'Slim opwarmen',
  'Warm on time, with the lowest water temperature that does it.': 'Op tijd warm, met de laagste watertemperatuur die dat haalt.',
  'The Hub starts heating early, so a room is warm at the time in its week program, with the lowest water temperature that still does it. Off: heating starts at the program time, so a room can stay cool for a while (floor heating an hour or more).': 'De Hub begint eerder met verwarmen, zodat een ruimte warm is op de tijd in het weekprogramma, met de laagste watertemperatuur die dat nog haalt. Uit: verwarmen begint pas op de programmatijd, dus een ruimte kan een tijdje koel blijven (vloerverwarming een uur of langer).',
  'Weather compensation': 'Weerafhankelijke regeling',
  'The colder it is outside, the warmer the water to your heating.': 'Hoe kouder het buiten is, hoe warmer het water naar je verwarming.',
  'The colder it is outside, the warmer the water to your heating gets, before the rooms cool down. The room temperature still corrects it. Without an outside temperature the normal room control is used.': 'Hoe kouder het buiten is, hoe warmer het water naar je verwarming wordt, nog voordat de ruimtes afkoelen. De ruimtetemperatuur stuurt nog bij. Zonder buitentemperatuur geldt de gewone ruimteregeling.',
  'Water temperature in hard frost (−10 °C)': 'Watertemperatuur bij strenge vorst (−10 °C)',
  'How warm the water gets at −10 °C outside.': 'Hoe warm het water wordt bij −10 °C buiten.',
  'How warm the water to your heating gets when it is −10 °C outside. In milder weather the Hub picks less. Not sure? Leave it on Automatic: the Hub learns this for your house.': 'Hoe warm het water naar je verwarming wordt als het −10 °C is buiten. Bij milder weer kiest de Hub minder. Niet zeker? Laat het op Automatisch staan: de Hub leert dit voor jouw huis.',
  'Lowest water temperature: automatic': 'Laagste watertemperatuur: automatisch',
  'The Hub finds it itself, never below 30 °C.': 'De Hub zoekt hem zelf uit, nooit onder 30 °C.',
  'On: the Hub finds the lowest water temperature itself, from what it learns about your boiler and house (never below 30 °C). Off: the value below.': 'Aan: de Hub zoekt de laagste watertemperatuur zelf uit, met wat hij leert over je ketel en huis (nooit onder 30 °C). Uit: de waarde hieronder.',
  'Lowest water temperature': 'Laagste watertemperatuur',
  'The lowest the Hub asks for while it heats ({minimum_range}).': 'Het laagste dat de Hub vraagt zolang hij verwarmt ({minimum_range}).',
  'Highest water temperature': 'Hoogste watertemperatuur',
  'Do you heat at a low temperature? Then set the highest water temperature to 55 °C: the Hub then never asks the boiler for warmer water.': 'Verwarm je op lage temperatuur? Zet de hoogste watertemperatuur dan op 55 °C: de Hub vraagt de ketel dan nooit warmer water.',
  'The most the Hub ever asks for ({maximum_range}).': 'Het meeste dat de Hub ooit vraagt ({maximum_range}).',
  'The highest water temperature the Hub ever asks for ({maximum_range}, above the lowest). Radiators often need 60–75 °C on cold days.': 'De hoogste watertemperatuur die de Hub ooit vraagt ({maximum_range}, boven de laagste). Radiatoren hebben op koude dagen vaak 60–75 °C nodig.',
  'This is your boiler\'s own setting.': 'Dit is de instelling van je ketel.',
  'With floor heating, raise the water temperature only if a maximum thermostat is at the pump.': 'Zet de watertemperatuur bij vloerverwarming alleen hoger als er een maximaalthermostaat bij de pomp zit.',
  'Your boiler is set to {n}. If you take that over, the boiler heats hotter and uses more.': 'Je ketel staat zelf op {n}. Neem je dat over, dan stookt de ketel heter en verbruikt hij meer.',
  'Do you have floor heating? Then set that room to floor heating first.': 'Heb je vloerverwarming? Zet die ruimte dan eerst op vloerverwarming.',
  'Take over': 'Overnemen',
  'The boiler itself goes up to {maximum}': 'De ketel zelf gaat tot {maximum}',
  'Pump control by the Hub': 'Pomp door de Hub',
  'The Hub switches the pump itself while it controls the boiler.': 'De Hub zet de pomp zelf aan en uit zolang hij de ketel regelt.',
  'On: the Hub switches the pump on and off itself, but only while it controls the boiler. Off: it only shows what it would do.': 'Aan: de Hub zet de pomp zelf aan en uit, maar alleen zolang hij de ketel regelt. Uit: hij laat alleen zien wat hij zou doen.',
  'Highest water temperature to the radiators': 'Hoogste watertemperatuur naar de radiatoren',
  'Highest temperature in the manifold': 'Hoogste temperatuur in de verdeler',
  'When the water to the radiators stays 5 °C above this for 2 minutes, the Hub switches the pump off: the mixing valve lets too hot water through.': 'Blijft het water naar de radiatoren 2 minuten lang 5 °C boven deze waarde, dan zet de Hub de pomp uit: de mengkraan laat te heet water door.',
  '50 °C is usual for a floor.': '50 °C is gebruikelijk voor een vloer.',
  'When the water to the floor stays 5 °C above this for 2 minutes, the Hub switches the pump off: the mixing valve lets too hot water through. 50 °C is usual for a floor.': 'Blijft het water naar de vloer 2 minuten lang 5 °C boven deze waarde, dan zet de Hub de pomp uit: de mengkraan laat te heet water door. 50 °C is gebruikelijk voor een vloer.',
  'Pump keeps running at most (minutes)': 'Pomp loopt hoogstens door (minuten)',
  '30 minutes is usual. The Hub must be able to measure the water going out and coming back.': '30 minuten is gebruikelijk. De Hub moet het water heen en terug kunnen meten.',
  'After the heat the pump keeps running while the water to the floor is still at least 2 °C warmer than the water back, so the floor takes up the remaining heat. It stops sooner once that difference is gone or a room is warm enough; this is the longest it keeps running. 30 minutes is usual. The Hub must be able to measure the water going out and coming back.': 'Na de warmte loopt de pomp door zolang het water naar de vloer nog minstens 2 °C warmer is dan het water terug, zodat de vloer de restwarmte opneemt. Hij stopt eerder zodra dat verschil weg is of een ruimte warm genoeg is; dit is het langst dat hij doorloopt. 30 minuten is gebruikelijk. De Hub moet het water heen en terug kunnen meten.',
  'After the heat the pump keeps running while the water to the radiators is still at least 2 °C warmer than the water back, so the radiators take up the remaining heat. It stops sooner once that difference is gone or a room is warm enough; this is the longest it keeps running. 30 minutes is usual. The Hub must be able to measure the water going out and coming back.': 'Na de warmte loopt de pomp door zolang het water naar de radiatoren nog minstens 2 °C warmer is dan het water terug, zodat de radiatoren de restwarmte opnemen. Hij stopt eerder zodra dat verschil weg is of een ruimte warm genoeg is; dit is het langst dat hij doorloopt. 30 minuten is gebruikelijk. De Hub moet het water heen en terug kunnen meten.',
  'Now: {value}': 'Nu: {value}',
  'Your value': 'Jouw waarde',
  'Value': 'Waarde',
  'Possible: {range}. Standard value: {standard}.': 'Mogelijk: {range}. Standaardwaarde: {standard}.',
  'Clear my values': 'Mijn waarden wissen',
  'Clear my values?': 'Mijn waarden wissen?',
  'Your own values are dropped. The fixed settings keep their values.': 'Je eigen waarden vervallen. De vaste instellingen houden hun waarde.',
  'Back to start values': 'Terug naar de beginwaarden',
  'Back to start values?': 'Terug naar de beginwaarden?',
  'All these settings go back to their start values. What the Hub learned about your rooms stays.': 'Al deze instellingen gaan terug naar hun startwaarden. Wat de Hub over je ruimtes leerde blijft.',
  'Set by the Hub itself': 'Door de Hub zelf ingesteld',
  'The Hub adjusts these itself, at most one small step a day.': 'De Hub past deze zelf aan, hoogstens één kleine stap per dag.',
  'Fixed settings': 'Vaste instellingen',
  'Keep this highest water temperature?': 'Deze hoogste watertemperatuur houden?',
  'You raised the highest water. Smart warm-up still works with the old water. Choose “Learn again” in each radiator room and under Heating and boiler.': 'Je hebt het hoogste water verhoogd. Slim opwarmen rekent nog met het oude water. Kies “Opnieuw leren” bij elke radiatorruimte en onder Verwarming en ketel.',
  'Save this maximum': 'Dit maximum opslaan',
  'The lowest and highest temperature of the water the boiler sends to the radiators and floor, for all rooms together.': 'De laagste en hoogste temperatuur van het water dat de ketel naar de radiatoren en vloer stuurt, voor alle ruimtes samen.',
  'While Pump control by the Hub is off, the Hub only shows what it would do with the pump and leaves the pump as it is. Switch it on once that looks right.': 'Zolang Pomp door de Hub uit staat, laat de Hub alleen zien wat hij met de pomp zou doen en laat hij de pomp zoals hij is. Zet het aan zodra dat klopt.',
  'The Hub adjusts most of these itself as it learns your house. Change one only if you want it differently.': 'De meeste past de Hub zelf aan terwijl hij je huis leert kennen. Wijzig er alleen een als je het anders wilt.',
  'The boiler\'s own settings, such as the hot water temperature.': 'De eigen instellingen van de ketel, zoals de warmwatertemperatuur.',
  'Connect the Hub first: Configure → Hub connection.': 'Verbind eerst de Hub: Configureren → Hub-verbinding.',
  'This Hub software does not offer this setting. Update the Hub (Software update) first.': 'Deze Hub-software heeft deze instelling niet. Werk de Hub eerst bij (Software bijwerken).',
  'The Hub did not save the change. Check the connection and try again.': 'De Hub heeft de wijziging niet opgeslagen. Controleer de verbinding en probeer het opnieuw.',
  'Enter whole degrees: minimum {minimum_range}, maximum {maximum_range}.': 'Vul hele graden in: minimum {minimum_range}, maximum {maximum_range}.',
  'The lowest water temperature must be below the highest.': 'De laagste watertemperatuur moet lager zijn dan de hoogste.',
  'Do your radiators need hot water? The boiler then heats hotter and uses more energy.': 'Klopt het dat je radiatoren heet water nodig hebben? De ketel stookt dan heter en verbruikt meer energie.',
  'This maximum is above your boiler\'s own maximum; the boiler does not go higher anyway.': 'Dit maximum ligt boven het eigen maximum van je ketel; de ketel gaat toch niet hoger.',
  'The Hub did not accept these water temperature limits. Older Hub software accepts at most 60 °C; update the Hub to use a higher maximum.': 'De Hub accepteert deze grenzen van de watertemperatuur niet. Oudere Hub-software accepteert hoogstens 60 °C; werk de Hub bij om een hoger maximum te gebruiken.',
  'The room plan was changed on the Hub twice while saving. Nothing was saved; try again.': 'Het ruimteplan is tijdens het opslaan twee keer op de Hub gewijzigd. Er is niets opgeslagen; probeer het opnieuw.',
  'The room plan is too large for the Hub (4 KB). Use shorter names, fewer sources or fewer switch times. Nothing was saved.': 'Het ruimteplan is te groot voor de Hub (4 KB). Gebruik kortere namen, minder bronnen of minder schakeltijden. Er is niets opgeslagen.',
  'The Hub refused the room plan. Nothing was saved.': 'De Hub weigerde het ruimteplan. Er is niets opgeslagen.',
  'The Hub could not be reached. Nothing was saved.': 'De Hub was niet bereikbaar. Er is niets opgeslagen.',
  'The Hub could not confirm that the room plan was saved. Check the room before trying again.': 'De Hub kon niet bevestigen dat het ruimteplan is opgeslagen. Controleer de ruimte voordat je het opnieuw probeert.',
  'The Hub returned a room plan this version cannot read. Update the Hub software and the integration together.': 'De Hub gaf een ruimteplan dat deze versie niet kan lezen. Werk de Hub-software en de integratie samen bij.',
  'The Hub no longer accepts the saved password. Home Assistant asks for the new one: Settings → Devices & services → Emthera → Re-authenticate.': 'De Hub accepteert het bewaarde wachtwoord niet meer. Home Assistant vraagt om het nieuwe: Instellingen → Apparaten en diensten → Emthera → Opnieuw verifiëren.',
  'The Hub did not store the change. Try again in a minute.': 'De Hub heeft de wijziging niet opgeslagen. Probeer het over een minuut opnieuw.',
  'The highest temperature in the manifold is at most 50 °C.': 'De hoogste temperatuur in de verdeler is hoogstens 50 °C.',
  'With a manifold in use, the Hub switches the pump. If you do not want that, choose Without a smart manifold for its rooms.': 'Bij een verdeler die in gebruik is, schakelt de Hub de pomp. Wil je dat niet, kies dan Zonder slimme verdeler voor zijn ruimtes.',
  'Update the Hub to set up the manifold here.': 'Werk de Hub bij om de verdeler hier in te stellen.',
  'The Hub did not answer, so the manifolds and radiator groups cannot be shown. Nothing was changed. Try again in a minute.': 'De Hub gaf geen antwoord, dus de verdelers en radiatorgroepen kunnen niet worden getoond. Er is niets gewijzigd. Probeer het over een minuut opnieuw.',
  'Enter a whole number within the limits.': 'Vul een heel getal binnen de grenzen in.',
  'This value is not possible. Use a value within {range}.': 'Deze waarde kan niet. Gebruik een waarde binnen {range}.',
  'The Hub refused the change. Nothing was saved.': 'De Hub weigerde de wijziging. Er is niets opgeslagen.',
  'The Hub could not confirm that the change was saved. Check the setting before trying again.': 'De Hub kon niet bevestigen dat de wijziging is opgeslagen. Controleer de instelling voordat je het opnieuw probeert.',
  'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.': 'De Hub heeft geen vrije websessie: sluit Hub-pagina\'s die je niet gebruikt, of wacht twee minuten, en probeer het opnieuw.',
  'This Hub software shows these settings but cannot change them from Home Assistant. Update the Hub (Software update) first.': 'Deze Hub-software toont deze instellingen, maar kan ze niet vanuit Home Assistant wijzigen. Werk de Hub eerst bij (Software bijwerken).',
  'The Hub could not confirm that the settings were saved. Check them on the Hub before trying again.': 'De Hub kon niet bevestigen dat de instellingen zijn opgeslagen. Controleer ze op de Hub voordat je het opnieuw probeert.',
  'The Hub is updating or restarting. Try again once its web page opens normally.': 'De Hub wordt bijgewerkt of start opnieuw. Probeer het opnieuw zodra zijn webpagina normaal opent.',
  'The Hub refused these settings. Nothing was saved.': 'De Hub weigerde deze instellingen. Er is niets opgeslagen.',
  'The Hub settings were changed meanwhile (on its web page?). Nothing was saved; try again.': 'De Hub-instellingen zijn intussen gewijzigd (op zijn webpagina?). Er is niets opgeslagen; probeer het opnieuw.',
  'The Hub still uses its factory password and accepts no changes until you choose a new one: Settings → Repairs → “The Hub still uses the factory password”.': 'De Hub gebruikt nog het fabriekswachtwoord en accepteert geen wijzigingen tot je een nieuw kiest: Instellingen → Reparaties → “De Hub gebruikt nog het fabriekswachtwoord”.',
  'Burner rest between starts': 'Rusttijd brander tussen starts',
  'The burner stays off at least this long before it starts again. So the boiler switches on and off less often.': 'De brander blijft minstens zo lang uit voordat hij weer start. Zo gaat de ketel minder vaak aan en uit.',
  'Shortest burner run': 'Kortste brandtijd',
  'Once the burner starts it runs at least this long, so every start is worth it.': 'Als de brander start, brandt hij minstens zo lang, zodat elke start de moeite waard is.',
  'Start heating when the room is this much below its target': 'Begin met verwarmen als de ruimte zoveel onder de gewenste temperatuur is',
  'A little more means fewer burner starts. A little less keeps the room closer to its target.': 'Iets meer betekent minder starts van de brander. Iets minder houdt de ruimte dichter bij de gewenste temperatuur.',
  'Stop heating when the room is this much above its target': 'Stop met verwarmen als de ruimte zoveel boven de gewenste temperatuur is',
  'Less means heating stops earlier, so the room gets less too warm.': 'Minder betekent dat het verwarmen eerder stopt, zodat de ruimte minder te warm wordt.',
  'How strongly the water temperature reacts to a cold room': 'Hoe sterk de watertemperatuur reageert op een koude ruimte',
  'Stronger warms up faster. Gentler gets less too warm and uses less gas.': 'Sterker warmt sneller op. Rustiger wordt minder te warm en verbruikt minder gas.',
  'Warm-up time for floor heating': 'Opwarmtijd voor vloerverwarming',
  'How early heating starts for the next program step, until a floor-heated room is learned.': 'Hoe vroeg het verwarmen start voor de volgende stap van het programma. Dit geldt tot een ruimte met vloerverwarming geleerd is.',
  'Warm-up time for radiators': 'Opwarmtijd voor radiatoren',
  'How early heating starts for the next program step, until a room with radiators is learned.': 'Hoe vroeg het verwarmen start voor de volgende stap van het programma. Dit geldt tot een ruimte met radiatoren geleerd is.',
  'Room correction on weather compensation': 'Ruimtecorrectie op de weerafhankelijke regeling',
  'How much a room that is too cold adds to the water temperature of weather compensation.': 'Hoeveel een te koude ruimte optelt bij de watertemperatuur van de weerafhankelijke regeling.',
  'Accepted warm-up time with the learned water temperature': 'Toegestane opwarmtijd met de geleerde watertemperatuur',
  'More allows a slower warm-up at a lower, more economical water temperature.': 'Meer staat langzamer opwarmen toe met een lagere, zuinigere watertemperatuur.',
  'Smallest night saving worth advising': 'Kleinste nachtbesparing die een advies waard is',
  'Below this saving the advice keeps your program\'s own night setback.': 'Is de besparing kleiner, dan houdt het advies de nachtverlaging van je eigen programma aan.',
  'Radiator group': 'Radiatorgroep',
  'Supply and return': 'Aanvoer en retour',
  'Your own sensor': 'Je eigen sensor',
  'Measured by the boiler': 'Gemeten door de ketel',
  'Lowest water temperature now: {value} (standard).': 'Laagste watertemperatuur nu: {value} (standaard).',
  'Lowest water temperature now: {value} (set by you).': 'Laagste watertemperatuur nu: {value} (door jou ingesteld).',
  'Lowest water temperature now: {value} (learned).': 'Laagste watertemperatuur nu: {value} (geleerd).'}};
const TITLES = {flow: 'Smart warm-up and heating curve', limits: 'Water temperature limits', circuits: 'Radiator groups and older floor groups',
 care: 'Comfort and boiler care', boiler: 'Boiler settings', water: 'Supply and return'};
const SUBTITLES = {
 limits: 'The lowest and highest temperature of the water the boiler sends to the radiators and floor, for all rooms together.',
 circuits: 'While Pump control by the Hub is off, the Hub only shows what it would do with the pump and leaves the pump as it is. Switch it on once that looks right.',
 care: 'The Hub adjusts most of these itself as it learns your house. Change one only if you want it differently.',
 boiler: 'The boiler\'s own settings, such as the hot water temperature.'};
const ERRORS = {
 connect_e32: 'Connect the Hub first: Configure → Hub connection.',
 // 1.4.4: Learn again: house (e32_learned.relearn_action).
 relearn_update_required: 'This Hub software cannot start learning again on request. Update the Hub first (Settings → Updates → Emthera Hub Software).',
 relearn_no_free_session: 'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.',
 relearn_failed: 'The Hub did not clear what it learned. Check the connection and try again.',
 e32_settings_update_required: 'This Hub software does not offer this setting. Update the Hub (Software update) first.',
 e32_flow_options_failed: 'The Hub did not save the change. Check the connection and try again.',
 e32_flow_limits_invalid: 'Enter whole degrees: minimum {minimum_range}, maximum {maximum_range}.',
 e32_flow_limits_order: 'The lowest water temperature must be below the highest.',
 e32_flow_limits_above_sixty: 'Do your radiators need hot water? The boiler then heats hotter and uses more energy.',
 e32_flow_limits_above_boiler: 'This maximum is above your boiler\'s own maximum; the boiler does not go higher anyway.',
 e32_rejected_flow_limits: 'The Hub did not accept these water temperature limits. Older Hub software accepts at most 60 °C; update the Hub to use a higher maximum.',
 e32_plan_changed: 'The room plan was changed on the Hub twice while saving. Nothing was saved; try again.',
 e32_plan_too_large: 'The room plan is too large for the Hub (4 KB). Use shorter names, fewer sources or fewer switch times. Nothing was saved.',
 e32_rejected: 'The Hub refused the room plan. Nothing was saved.',
 e32_unreachable: 'The Hub could not be reached. Nothing was saved.',
 e32_unconfirmed: 'The Hub could not confirm that the room plan was saved. Check the room before trying again.',
 e32_plan_invalid: 'The Hub returned a room plan this version cannot read. Update the Hub software and the integration together.',
 e32_password_changed: 'The Hub no longer accepts the saved password. Home Assistant asks for the new one: Settings → Devices & services → Emthera → Re-authenticate.',
 heating_circuit_failed: 'The Hub did not store the change. Try again in a minute.',
 heating_valve_not_open: 'The valve is now at {n} %. Open it first (at least 40 %); then the Hub can learn it.',
 heating_valve_not_open_unknown: 'Open the valve first (at least 40 %). Then the Hub can learn it.',
 heating_manifold_above_limit: 'The highest temperature in the manifold is at most 50 °C.',
 heating_pump_not_switched: 'With a manifold in use, the Hub switches the pump. If you do not want that, choose Without a smart manifold for its rooms.',
 heating_circuit_unreadable: 'The Hub did not answer, so the manifolds and radiator groups cannot be shown. Nothing was changed. Try again in a minute.',
 whole_number_invalid: 'Enter a whole number within the limits.',
 care_value_invalid: 'This value is not possible. Use a value within {range}.',
 care_rejected: 'The Hub refused the change. Nothing was saved.',
 care_unconfirmed: 'The Hub could not confirm that the change was saved. Check the setting before trying again.',
 care_unreachable: 'The Hub could not be reached. Nothing was saved.',
 care_no_free_session: 'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.',
 care_update_required: 'This Hub software shows these settings but cannot change them from Home Assistant. Update the Hub (Software update) first.',
 e32_settings_unreachable: 'The Hub could not be reached. Nothing was saved.',
 e32_settings_unconfirmed: 'The Hub could not confirm that the settings were saved. Check them on the Hub before trying again.',
 e32_settings_no_free_session: 'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.',
 e32_settings_busy: 'The Hub is updating or restarting. Try again once its web page opens normally.',
 e32_settings_invalid: 'The Hub refused these settings. Nothing was saved.',
 e32_settings_changed: 'The Hub settings were changed meanwhile (on its web page?). Nothing was saved; try again.',
 e32_settings_password_default: 'The Hub still uses its factory password and accepts no changes until you choose a new one: Settings → Repairs → “The Hub still uses the factory password”.'};
// The knobs of Comfort and boiler care (Configure's names, the E32 Home page's explanation).
const KNOBS = {
 min_off_s: ['Burner rest between starts', 'The burner stays off at least this long before it starts again. So the boiler switches on and off less often.'],
 min_on_s: ['Shortest burner run', 'Once the burner starts it runs at least this long, so every start is worth it.'],
 heat_start_c: ['Start heating when the room is this much below its target', 'A little more means fewer burner starts. A little less keeps the room closer to its target.'],
 heat_stop_c: ['Stop heating when the room is this much above its target', 'Less means heating stops earlier, so the room gets less too warm.'],
 flow_per_degree_c: ['How strongly the water temperature reacts to a cold room', 'Stronger warms up faster. Gentler gets less too warm and uses less gas.'],
 floor_lead_min_per_c: ['Warm-up time for floor heating', 'How early heating starts for the next program step, until a floor-heated room is learned.'],
 radiator_lead_min_per_c: ['Warm-up time for radiators', 'How early heating starts for the next program step, until a room with radiators is learned.'],
 curve_correction_pct: ['Room correction on weather compensation', 'How much a room that is too cold adds to the water temperature of weather compensation.'],
 learned_accept_pct: ['Accepted warm-up time with the learned water temperature', 'More allows a slower warm-up at a lower, more economical water temperature.'],
 night_saving_min_pct: ['Smallest night saving worth advising', 'Below this saving the advice keeps your program\'s own night setback.']};
// A floor circuit is called what the Hub calls it: Manifold. A radiator group is not one.
const CIRCUITS = {floor: 'Manifold', radiators: 'Radiator group'};
const manifolds = circuits => !!circuits?.some(c => c.slim || c.kind !== 'radiators');
// The title of a manifold's form: its own name, else the Hub's word by its place (the panel's catalogue has "Manifold 2").
const manifoldTitle = model => {
 const live = model?.live || {}, it = live.manifold, i = it ? (live.manifolds || []).findIndex(x => x.id === it.id) : -1;
 return it?.name || (i > 0 ? 'Manifold 2' : 'Manifold');   // at most two manifolds (ManifoldForm.h)
};
// F-2a: a manifold of the Hub's room form is shown under its own name, else the Hub's word (a second one numbered).
const circuitName = (t, c) => c.slim ? (c.name || (c.n > 1 ? t('Manifold {n}', {n: c.n}) : t('Manifold'))) : t(CIRCUITS[c.kind] || 'Manifold');
const NOW = {standard: 'Lowest water temperature now: {value} (standard).', own: 'Lowest water temperature now: {value} (set by you).',
 learned: 'Lowest water temperature now: {value} (learned).'};
const CSS = `.ot-heating{display:block}.ht-status{margin:-8px 0 var(--ot-s3)}.ht-status strong{font-weight:700}
.ht-offer{display:grid;justify-items:start;gap:var(--ot-s2);margin:0 0 var(--ot-s3)}.ht-offer .help{margin:0}.ot-heating .ot-more-text{white-space:pre-line}
.ht-stack{display:grid;gap:var(--ot-s3)}.ht-relearn{display:grid;justify-items:start;gap:var(--ot-s2)}.ht-relearn-said:empty{display:none}
.ht-list .row{min-height:64px}.ht-list .row-line{overflow-wrap:anywhere}
.ht-knobs{display:flex;flex-direction:column;margin:0 calc(-1 * var(--ot-s4))}
.ht-knob{display:flex;align-items:center;gap:var(--ot-s2);border-top:1px solid var(--ot-divider);padding-right:var(--ot-s2)}.ht-knob:first-child{border-top:0}
.ht-open{flex:1 1 auto;min-width:0;display:grid;gap:2px;align-content:center;min-height:56px;padding:var(--ot-s2) var(--ot-s1) var(--ot-s2) var(--ot-s4);
border:0;background:none;color:inherit;font:inherit;text-align:left;cursor:pointer;border-radius:var(--ot-radius-s)}
.ht-knob:hover .ht-name{color:var(--ot-link)}.ht-open:focus-visible{outline:3px solid var(--ot-accent);outline-offset:-3px}.ht-name{font-weight:500;overflow-wrap:anywhere}
.ht-chevron{flex:none;display:flex;align-items:center;justify-content:center;width:32px;min-height:56px;padding:0;border:0;background:none;color:var(--ot-muted);cursor:pointer}
.ht-plain>.fields>.field:first-child{padding-top:var(--ot-s1)}
.ht-now{font-size:var(--ot-text-m);color:var(--ot-fg);font-variant-numeric:tabular-nums}.ht-knob.changed .ht-now{color:var(--ot-link)}
.ht-auto>.field{padding:0;margin:0;border:0}.ht-auto .toggle-row{gap:var(--ot-s2)}.ht-auto .label{font-size:var(--ot-text-s);font-weight:400;color:var(--ot-muted)}
.ht-auto .mark,.ht-auto .help{display:none}
.ht-sub>.btn{margin:-4px 0 var(--ot-s2) -8px}.ht-why{padding:var(--ot-s1) 0 var(--ot-s2)}
.ht-fact{margin:var(--ot-s1) 0;font-size:var(--ot-text-m,16px)}
/* VALVE-PAGE-1: the valve's learning is read on a phone: its label and the Hub's lines are 16 px, its two explanations 14 px */
[data-learn] .label,[data-learn] [data-learn-line]{font-size:16px}[data-learn] [data-fact=learn-about],[data-learn] [data-fact=learn-before]{font-size:14px}
.ht-actions{display:flex;flex-wrap:wrap;gap:var(--ot-s2);margin-top:var(--ot-s4)}
.ht-stop{margin-top:var(--ot-s4);display:flex}
.ht-boiler .row-line[data-read-only]{font-size:14px;line-height:20px}
.ht-boiler>.card+.card,.ht-boiler>.card+.ot-card,.ht-boiler>.ht-text+.card{margin-top:var(--ot-s3)}.ht-boiler .ot-card-head>.btn{margin-left:auto}
.ot-card>.ht-settings{margin:var(--ot-s3) calc(-1 * var(--ot-s4)) calc(-1 * var(--ot-s4));border-width:1px 0 0;border-radius:0 0 var(--ot-radius) var(--ot-radius)}
.ht-settings .row{min-height:64px}.ht-settings .row-value{color:var(--ot-fg);font-weight:500;font-variant-numeric:tabular-nums;white-space:normal;text-align:right;max-width:45%}
.ht-settings .row:disabled,.ht-readonly .row{cursor:default}.ht-readonly .row:hover .row-label{color:inherit}.ht-settings .row:disabled .chevron{visibility:hidden}.ht-settings .ot-chip{font-weight:500}
.ht-card-head{display:flex;align-items:center;justify-content:space-between;gap:var(--ot-s2);flex-wrap:wrap}
.ht-tick{display:flex;gap:10px;align-items:flex-start;min-height:44px;padding:var(--ot-s2) 0;cursor:pointer;font-weight:500}
.ht-tick input{flex:none;width:20px;height:20px;margin:1px 0 0;accent-color:var(--ot-fill)}.ht-tick input:focus-visible{outline:3px solid var(--ot-accent);outline-offset:2px}
.ht-text{display:grid;gap:var(--ot-s2)}.ht-text strong{font-weight:700}.ht-allow .btn.filled{margin-top:var(--ot-s2)}
.ht-dialog{width:min(480px,calc(100vw - 32px))}.ht-dialog .ht-text{margin-bottom:var(--ot-s3)}.ht-dialog .field{margin:0;padding:var(--ot-s2) 0 0;border:0}
.ht-dialog .actions{align-items:center}.ht-dialog .error{color:var(--ot-error);font-weight:500}
@media(max-width:420px){.ht-knobs{margin:0 calc(-1 * var(--ot-s3))}.ht-open{padding-left:var(--ot-s3)}.ht-knob{padding-right:var(--ot-s1)}
.ot-card>.ht-settings{margin:var(--ot-s3) calc(-1 * var(--ot-s3)) calc(-1 * var(--ot-s3))}.ht-dialog .actions{flex-direction:column-reverse;align-items:stretch}}`;

const fmt = (lang, v) => (typeof v === 'number' ? v.toLocaleString(lang) : String(v ?? ''));
const span = (lang, a, b, unit) => `${fmt(lang, a)}–${fmt(lang, b)} ${unit}`;
// A sentence whose placeholder the answer left out reads without it ("… reached. Nothing …", not "({error})").
const clean = text => String(text).replace(/ ?\(\{\w+\}\)/g, '');
// "**off**: the E32 …" with the bold part bold.
const rich = (h, text) => String(text).split('**').map((part, i) => (i % 2 ? h('strong', {text: part}) : part));
const paragraphs = (h, texts) => h('div', {class: 'ht-text'}, ...texts.map(text => h('p', {}, ...rich(h, text))));

// The editable values of a screen (its model names it); the list and Boiler settings edit nothing through the save bar.
function values(m) {
 const pick = keys => Object.fromEntries(keys.filter(k => k in m).map(k => [k, m[k]]));
 if (m.screen === 'flow') return pick(['smart_warm_up', 'weather_compensation', 'hard_frost_water_temperature']);
 if (m.screen === 'limits') return pick(['minimum_flow_automatic', 'minimum_flow_temperature', 'maximum_flow_temperature']);
 if (m.screen === 'circuits' || m.screen === 'manifolds') return pick(Object.keys(m).filter(k => k.includes(':')));
 if (m.screen === 'manifold') return manifoldPart.formValues(m);
 if (m.screen === 'water') return pick(['supply', 'supply_sensor', 'return', 'return_sensor']);
 // Care (1.4.2): an automatic knob's value is the self-tuning's, under live (outside the token); it starts your own.
 if (m.screen === 'care') return {...pick(Object.keys(m).filter(k => k.includes(':'))), ...Object.fromEntries(Object.entries(m.live || {})
  .filter(([k]) => k.startsWith('value:') && !(k in m)))};
 return {};
}

// The highest water temperature worth a question first (e32_flow.limit_warnings): above 60 °C and higher than the number that
// stood (1.4.14 H3: one question, not for floor heating at 55), above the boiler's own maximum. Values in the user's unit, as the model gives them.
function warnings(v, m) {
 const high = v.maximum_flow_temperature, boiler = m.live?.boiler_maximum, out = [];
 if (typeof high !== 'number') return out;
 if (high > m.ask_above && high > m.maximum_flow_temperature) out.push([ERRORS.e32_flow_limits_above_sixty, {}]);
 if (typeof boiler === 'number' && high > boiler) out.push([ERRORS.e32_flow_limits_above_boiler, {}]);
 return out;
}

// KLEIN-8 punt 2: after a saved raise ("Take over" too) that makes the water at the boiler hotter, one advice. Smart warm-up
// still counts with the old water; the server says whether that is true here (live.relearn). The Hub says it in the same words.
function raisedAdvice(before, after, t) {
 if (!before?.live?.relearn) return null;
 const cap = before.live.boiler_maximum ?? Infinity;
 return Math.min(after.maximum_flow_temperature, cap) > Math.min(before.maximum_flow_temperature, cap)
  ? [t('You raised the highest water. Smart warm-up still works with the old water. Choose “Learn again” in each radiator room and under Heating and boiler.')] : null;
}

/* ---- the list ---- */
// The Boiler settings row: off, on with the changes of today, a change running, or the boiler to check (telemetry).
function boilerLine(t, now) {
 if (!now || (now.ems_plus && now.state !== 'blocked')) return '';   // EMS+: nothing to switch on, so no "Off"
 if (now.state === 'blocked') return t('Check the boiler');
 if (now.state === 'busy') return t('On · a change is running');
 if (now.state === 'on') return now.writes_today ? t('On · {n} changes today', {n: now.writes_today}) : t('On');
 return t('Off');
}
function list(ctx) {
 const {kit, t, model: m, lang} = ctx, rows = [];
 if (m.flow_offered) {
  const f = m.flow;
  rows.push(ctx.row({label: t('Smart warm-up and heating curve'), icon: 'clock', route: '#heating/flow', data: {item: 'flow'},
   summary: f ? [[f.smart_warm_up ? t('Smart warm-up: on') : t('Smart warm-up: off'),
    f.weather_compensation ? t('Weather compensation: on') : t('Weather compensation: off')].join(' · ')] : []}));
 }
 const l = m.limits;
 let limits = '';
 if (l && typeof l.maximum === 'number') {
  if (l.automatic === true) {
   const now = m.live?.minimum_now;
   limits = now ? t('At most {high}, lowest automatic (now {now})', {high: `${fmt(lang, l.maximum)} ${m.unit}`, now: `${fmt(lang, now.value)} ${m.unit}`})
    : t('At most {high}, lowest automatic', {high: `${fmt(lang, l.maximum)} ${m.unit}`});
  } else if (typeof l.minimum === 'number') limits = span(lang, l.minimum, l.maximum, m.unit);
 }
 rows.push(ctx.row({label: t('Water temperature limits'), icon: 'limits', summary: [limits], route: '#heating/limits', data: {item: 'limits'}}));
 // 1.4.13 (H1): on a Hub with the manifolds' form the row "Manifold" is always there; else "Heating circuits" as in 1.4.12.
 if (Array.isArray(m.manifolds)) rows.push(ctx.row({label: t('Manifold'), icon: 'floor', route: '#heating/manifold', data: {item: 'manifold'},
  // P19: the line under the row never only repeats the row's own word.
  summary: [m.manifolds.map(c => c.name || (c.n > 1 ? t('Manifold {n}', {n: c.n}) : t('Manifold'))).join(' · ')].filter(line => line !== t('Manifold'))}));
 else if (m.circuits?.length) rows.push(ctx.row({label: manifolds(m.circuits) ? t('Manifold') : t('Radiator groups and older floor groups'), icon: 'floor', route: '#heating/circuits', data: {item: 'circuits'},
  summary: [m.circuits.map(c => circuitName(t, c)).join(' · ')].filter(line => line !== t('Manifold'))}));
 if (m.care_offered) rows.push(ctx.row({label: t('Comfort and boiler care'), icon: 'thermostat', route: '#heating/care', data: {item: 'care'},
  summary: m.care ? [!m.care.yours ? t('Automatic') : m.care.yours === 1 ? t('1 setting set by you') : t('{n} settings set by you', {n: m.care.yours})] : []}));
 if (m.boiler_settings) {
  const now = m.live?.boiler_settings;
  rows.push(ctx.row({label: t('Boiler settings'), icon: 'wrench', route: '#heating/boiler',
   data: {item: 'boiler'}, summary: [boilerLine(t, now)]}));
 }
 // 1.4.14 (own_water.py): your own sensors for the supply and the return, only on a Hub that has the choice.
 if (typeof m.live?.water === 'boolean') rows.push(ctx.row({label: t('Supply and return'), icon: 'thermometer', route: '#heating/water', data: {item: 'water'},
  summary: [m.live.water ? t('Your own sensor') : t('Measured by the boiler')]}));
 const box = kit.h('div', {class: 'card list ht-list'}, ...rows);
 const stack = [yourBoiler(ctx), box];
 // 1.4.4 (plan 2.3): Learn again for the house, under the list, only on firmware that offers it, for an administrator.
 if (m.relearn && !ctx.readOnly) stack.push(relearnHouse(ctx));
 return kit.h('div', {class: 'ht-stack'}, ...stack);
}
// 1.4.12: one line for your boiler. You choose it on the Hub (the screen "Kies je ketel"); here it is shown, never changed. The
// words for the three "other" boilers and for no choice are this module's own (A3); the type or family comes as a name.
const OTHER = {ems: 'Other EMS boiler', ems_plus: 'Other EMS+ boiler', opentherm: 'Other OpenTherm boiler'};
function yourBoiler(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit, c = m.boiler_choice || {};
 const said = h('div', {class: 'ht-relearn-said', 'data-boiler-said': ''});
 const go = kit.button(t('Open the Hub'), async () => {
  go.disabled = true; said.replaceChildren();
  try { const answer = await ctx.action('boiler_choice_page', {}); if (answer?.url) window.open(answer.url, '_blank', 'noopener'); }
  catch (err) { said.replaceChildren(kit.inlineError(err?.text || ctx.errorText(err?.code || 'unknown'))); }
  go.disabled = false;
 }, 'outlined', {'data-action': 'boiler-choice'});
 return kit.card({title: t('Your boiler'), icon: 'fire', summary: [c.name || (c.other ? t(OTHER[c.other]) : t('No boiler selected yet'))],
  cls: 'form ht-relearn ht-boiler', data: {boiler: 'choice'}},
  h('p', {class: 'help', text: t('You choose your boiler on the Hub.')}),
  c.update ? h('p', {class: 'help', 'data-boiler-update': '', text: t('Update the Hub to see the boiler you chose on it here.')}) : null,
  ctx.readOnly ? null : go, said);
}
function relearnHouse(ctx) {
 const {kit, t} = ctx, {h} = kit, said = h('div', {class: 'ht-relearn-said', 'data-relearn-said': ''});
 const go = kit.button(t('Learn again'), async () => {
  if (!(await kit.confirm(go.getRootNode(), {title: t('Clear what the Hub learned for the house?'), text: t('It learns again by itself; the week programs stay.'),
   confirm: t('Learn again'), lang: ctx.lang}))) return;
  go.disabled = true; said.replaceChildren();
  try { await ctx.action('relearn', {house: true}); said.replaceChildren(kit.notice(t('Cleared: the Hub starts learning the house again.'), 'success')); }
  catch (err) { said.replaceChildren(kit.inlineError(err?.text || ctx.errorText(err?.code || 'unknown'))); }
  go.disabled = false;
 }, 'outlined', {'data-relearn': ''});
 return kit.card({title: t('Learn again: house'), icon: 'clock', cls: 'form ht-relearn', data: {relearn: 'house'}},
  h('p', {class: 'help', text: t('Clears what the Hub learned about the whole house: the weather compensation and the water and rhythm of the boiler. It learns them again by itself; the week programs and the settings stay.')}),
  go, said);
}

/* ---- Smart warm-up and heating curve ---- */
function flow(ctx) {
 const {kit, t, values: v} = ctx, parts = [];
 parts.push(ctx.field('toggle', 'smart_warm_up', {label: t('Smart warm-up'), help: t('Warm on time, with the lowest water temperature that does it.'),
  more: t('The Hub starts heating early, so a room is warm at the time in its week program, with the lowest water temperature that still does it. Off: heating starts at the program time, so a room can stay cool for a while (floor heating an hour or more).')}));
 parts.push(ctx.field('toggle', 'weather_compensation', {label: t('Weather compensation'), help: t('The colder it is outside, the warmer the water to your heating.'),
  more: t('The colder it is outside, the warmer the water to your heating gets, before the rooms cool down. The room temperature still corrects it. Without an outside temperature the normal room control is used.')}));
 const choices = [{value: 'automatic', label: t('Automatic')}];
 for (let c = 25; c <= 80; c++) choices.push({value: String(c), label: kit.together(`${c} °C`)});
 parts.push(ctx.field('select', 'hard_frost_water_temperature', {label: t('Water temperature in hard frost (−10 °C)'), options: choices,
  help: kit.together(t('How warm the water gets at −10 °C outside.')),
  more: t('How warm the water to your heating gets when it is −10 °C outside. In milder weather the Hub picks less. Not sure? Leave it on Automatic: the Hub learns this for your house.')}));
 return kit.card({cls: 'form ht-plain'}, kit.h('div', {class: 'fields'}, ...parts));
}

/* ---- the water temperature limits ---- */
function limits(ctx) {
 const {kit, t, values: v, model: m, lang} = ctx, {h} = kit, unit = m.unit, live = m.live || {};
 const range = r => span(lang, r[0], r[1], unit), parts = [];
 // The boiler's own maximum: the screen's one status line.
 const status = typeof live.boiler_maximum === 'number'
  ? h('div', {class: 'ht-status', 'data-live': 'boiler_maximum'}, kit.statusLine(t('The boiler itself goes up to {maximum}', {maximum: `${fmt(lang, live.boiler_maximum)} ${unit}`}), 'rest')) : null;
 let lowest = null;
 if ('minimum_flow_automatic' in v) {
  const now = live.minimum_now && NOW[live.minimum_now.kind] ? t(NOW[live.minimum_now.kind], {value: `${fmt(lang, live.minimum_now.value)} ${unit}`}) : null;
  parts.push(ctx.field('toggle', 'minimum_flow_automatic', {label: t('Lowest water temperature: automatic'), help: kit.together(now || t('The Hub finds it itself, never below 30 °C.')),
   more: t('On: the Hub finds the lowest water temperature itself, from what it learns about your boiler and house (never below 30 °C). Off: the value below.'),
   // The lowest value is the E32's own while automatic: its field waits until you switch automatic off.
   onChange: on => { if (lowest) lowest.hidden = on === true; }}));
 }
 lowest = ctx.field('stepper', 'minimum_flow_temperature', {label: t('Lowest water temperature'), unit, step: 1, min: m.minimum_range[0], max: m.minimum_range[1],
  help: kit.together(t('The lowest the Hub asks for while it heats ({minimum_range}).', {minimum_range: range(m.minimum_range)}))});
 lowest.hidden = v.minimum_flow_automatic === true;
 parts.push(lowest);
 // 1.4.14 (H6): where the number comes from when it is the boiler's own setting. The one sentence about the maximum thermostat where
 // a room has floor heating (it replaces the warning above 50 °C) stands behind "More", as on the Hub's "?"; the Hub offers nothing then.
 const origin = live.standard === 'boiler' ? ' ' + t('This is your boiler\'s own setting.') : '';
 parts.push(ctx.field('stepper', 'maximum_flow_temperature', {label: t('Highest water temperature'), unit, step: 1, min: m.maximum_range[0], max: m.maximum_range[1],
  help: kit.together(t('The most the Hub ever asks for ({maximum_range}).', {maximum_range: range(m.maximum_range)}) + origin),
  more: t('The highest water temperature the Hub ever asks for ({maximum_range}, above the lowest). Radiators often need 60–75 °C on cold days.', {maximum_range: range(m.maximum_range)})
   + ' ' + t('Do you heat at a low temperature? Then set the highest water temperature to 55 °C: the Hub then never asks the boiler for warmer water.')
   + (live.floor ? ' ' + t('With floor heating, raise the water temperature only if a maximum thermostat is at the pump.') : '')}));
 // 1.4.14 (H2): the Hub's offer, a quiet block under the field, with the Hub's own sentences: what the boiler itself is set to and what taking
 // it over means, the sentence of Aanvulling A (a floor still set as radiators: set it to floor heating first) and one button. The button is the "yes": no
 // second question. Nothing is behind "More" here (one "More" per field). No "no" is stored: the block stands as long as the offer holds.
 const value = typeof live.offer === 'number' ? `${fmt(lang, live.offer)} ${unit}` : null;
 const offer = value ? h('div', {class: 'ht-offer', 'data-offer': ''},
  h('p', {class: 'help', text: kit.together(t('Your boiler is set to {n}. If you take that over, the boiler heats hotter and uses more.', {n: value}))}),
  h('p', {class: 'help', text: t('Do you have floor heating? Then set that room to floor heating first.')}),
  kit.button(t('Take over'), () => ctx.act({take_over: true}), 'outlined', {'data-action': 'take_over', disabled: ctx.readOnly})) : null;
 return h('div', {}, status, kit.card({cls: 'form ht-plain'}, h('div', {class: 'fields'}, ...parts), offer));
}

/* ---- the heating circuits ---- */
// VALVE-PAGE-1: what the Hub says about its learning of a manifold's valve, one line per [key, parameters] of the model's
// live.learn:<id> (valve_learn.py lines); the sentences are the Hub's own (data/html/floor.js).
function learnLine(ctx, key, p) {
 const {t, lang} = ctx, n = v => fmt(lang, v);
 const times = k => (k === 1 ? t('once') : t('{k} times', {k: n(k)}));
 const delay = d => (d < 0.5 ? t('less than a minute') : Math.round(d) === 1 ? t('about 1 minute') : t('about {d} minutes', {d: n(Math.round(d))}));
 const word = share => (share < 10 ? t('barely') : share < 35 ? t('a little') : share <= 70 ? t('clearly') : t('much'));
 if (key === 'fault') return t('The valve does not open. The floor may stay cold. Check that the valve is within reach and that its battery is full.');
 if (key === 'after_off') return t('The valve stays at its open position. Its own regulation is off.');
 if (key === 'too_low') return typeof p.n === 'number' ? t('The valve\'s open position is {n} %. That is too little for the floor. Switch it off, open the valve and switch it on again.', {n: n(p.n)})
  : t('The valve\'s open position is too little for the floor. Switch it off, open the valve and switch it on again.');
 if (key === 'no_effect') return t('This valve does not seem to change the water. The Hub runs no more tests until you switch it on again.');
 if (key === 'stepping') return t('Test running: the valve stands at {p} % for 7 minutes.', {p: n(p.p)});
 if (key === 'closed_hot') return t('Closed: the boiler makes hot water.');
 if (key === 'closed_others') return t('Closed: the boiler heats for other rooms.');
 if (key === 'held') return t('Held open: a room is colder than 10 °C.');
 if (key === 'no_closing') return t('The Hub does not close the valve now: it cannot remember it (storage full).');
 if (key === 'learned') {
  if (typeof p.share === 'number') return t('Measured {times}. At {step} % the valve makes the water in the manifold {word} cooler, after {delay}.', {times: times(p.k), step: n(p.step), word: word(p.share), delay: delay(p.delay)});
  return typeof p.delay === 'number' ? t('Measured {times}. The water in the manifold shows a change after {delay}.', {times: times(p.k), delay: delay(p.delay)}) : t('Measured {times}.', {times: times(p.k)});
 }
 return t('Not measured yet. The first test comes when the floor heats calmly.');
}
// The one switch of the valve's learning (the Hub's own page has the same, where the manifold is changed), what it does, the line
// shown before switching on, and what the Hub says now.
function learnBlock(ctx, c) {
 const {kit, t, model: m} = ctx, key = c.key || `${c.id}:valve_learn`;
 // 1.4.13 (the manifold's form, few words on first view): what it does and the line before switching on behind one tap.
 if (c.fold) return kit.h('div', {class: 'fields', 'data-learn': ''},
  ctx.field('toggle', key, {label: t('The Hub learns the valve'), more: [t("When the floor's pump is off and the boiler heats something else, the Hub closes the valve. Once a day it runs a short test of 7 minutes. What limits the water to your floor stays as it is."),
   ctx.values[key] === true ? '' : t("The Hub switches off the valve's own regulation and keeps it open at its position now. If the valve regulated by itself until now, that changes.")].filter(Boolean).join(' ')}),
  ...(c.lines || []).map(([line, p]) => kit.h('p', {class: 'ht-fact', 'data-learn-line': line}, learnLine(ctx, line, p))));
 const before = kit.h('p', {class: 'ht-fact', 'data-fact': 'learn-before'}, t('The Hub switches off the valve\'s own regulation and keeps it open at its position now. If the valve regulated by itself until now, that changes.'));
 before.hidden = ctx.values[key] === true;
 return kit.h('div', {class: 'fields', 'data-learn': ''},
  ctx.field('toggle', key, {label: t('The Hub learns the valve'), onChange: on => { before.hidden = on === true; }}),
  kit.h('p', {class: 'ht-fact', 'data-fact': 'learn-about'}, t('When the floor\'s pump is off and the boiler heats something else, the Hub closes the valve. Once a day it runs a short test of 7 minutes. What limits the water to your floor stays as it is.')),
  before,
  ...(c.lines || m.live?.[`learn:${c.id}`] || []).map(([line, p]) => kit.h('p', {class: 'ht-fact', 'data-learn-line': line}, learnLine(ctx, line, p))));
}
function circuits(ctx) {
 const {kit, t, model: m} = ctx;
 // H6: a Hub without the manifolds' form shows this screen as in 1.4.12, with one line that the Hub must be updated first.
 const update = m.update_hub ? kit.h('p', {class: 'help', 'data-update-hub': ''}, t('Update the Hub to set up the manifold here.')) : null;
 return kit.h('div', {}, update, ...m.circuits.map(c => c.slim ? kit.card({title: circuitName(t, c), icon: 'floor', cls: 'form', data: {circuit: c.id, manifold: ''}},
  kit.h('div', {class: 'fields'},
   // G3: a manifold of the Hub's room form is set on the Hub, at its room; here it is shown, never changed.
   c.rooms?.length ? kit.h('p', {class: 'ht-fact', 'data-fact': 'rooms'}, t('Rooms: {rooms}', {rooms: c.rooms.map(r => r.name).join(', ')})) : null,
   kit.h('p', {class: 'ht-fact', 'data-fact': 'highest'}, t('Highest temperature in the manifold: {n} °C', {n: c.highest})),
   kit.h('p', {class: 'ht-fact', 'data-fact': 'state'}, c.in_use ? t('In use') : t('Not yet mounted')),
   `${c.id}:valve_learn` in m ? learnBlock(ctx, c) : null))
  : kit.card({title: circuitName(t, c), icon: c.kind === 'radiators' ? 'radiator' : 'floor', cls: 'form',
  data: {circuit: c.id}}, kit.h('div', {class: 'fields'},
  ctx.field('toggle', `control:${c.id}`, {label: t('Pump control by the Hub'), help: t('The Hub switches the pump itself while it controls the boiler.'),
   more: t('On: the Hub switches the pump on and off itself, but only while it controls the boiler. Off: it only shows what it would do.')}),
  ctx.field('stepper', `max_supply_c:${c.id}`, c.kind === 'radiators'
   ? {label: t('Highest water temperature to the radiators'), unit: '°C', step: 1, min: 30, max: 70,
    more: t('When the water to the radiators stays 5 °C above this for 2 minutes, the Hub switches the pump off: the mixing valve lets too hot water through.')}
   : {label: t('Highest temperature in the manifold'), unit: '°C', step: 1, min: 30, max: 70, help: kit.together(t('50 °C is usual for a floor.')),
   more: t('When the water to the floor stays 5 °C above this for 2 minutes, the Hub switches the pump off: the mixing valve lets too hot water through. 50 °C is usual for a floor.')}),
  ctx.field('stepper', `run_on_max_minutes:${c.id}`, {label: t('Pump keeps running at most (minutes)'), step: 1, min: 0, max: 120, help: t('30 minutes is usual. The Hub must be able to measure the water going out and coming back.'),
   more: t(c.kind === 'radiators' ? 'After the heat the pump keeps running while the water to the radiators is still at least 2 °C warmer than the water back, so the radiators take up the remaining heat. It stops sooner once that difference is gone or a room is warm enough; this is the longest it keeps running. 30 minutes is usual. The Hub must be able to measure the water going out and coming back.' : 'After the heat the pump keeps running while the water to the floor is still at least 2 °C warmer than the water back, so the floor takes up the remaining heat. It stops sooner once that difference is gone or a room is warm enough; this is the longest it keeps running. 30 minutes is usual. The Hub must be able to measure the water going out and coming back.')})))));
}

/* ---- Comfort and boiler care: a compact list; each setting its own small screen inside the page ---- */
// The setting whose screen is open, for the page's values it was opened on: a redraw of that page (an error after a save)
// keeps it open; a fresh page (another visit, a save that went through) shows the list.
const careOpen = {values: null, key: null};
function care(ctx) {
 const {kit, t, values: v, model: m, lang} = ctx, {h} = kit, rows = {auto: [], fixed: []}, subs = {}, opens = {};
 const shown = (k, value) => kit.together(`${fmt(lang, value)} ${k.unit}`);
 // The value in effect: yours, or (automatic) the self-tuning's, which the model gives under live since 1.4.2.
 const cur = k => m[`value:${k.key}`] ?? m.live?.[`value:${k.key}`];
 const now = k => (k.automatic_knob && v[`auto:${k.key}`] === true ? cur(k) : v[`value:${k.key}`]);
 const listView = h('div', {class: 'ht-care-list'}), subView = h('div', {class: 'ht-care-subs'});
 const show = key => {
  careOpen.values = v; careOpen.key = key;
  listView.hidden = !!key;
  for (const [k, el] of Object.entries(subs)) el.hidden = k !== key;
  queueMicrotask(() => (key ? subs[key]?.querySelector('.btn') : opens[careOpen.last])?.focus?.());
  if (key) careOpen.last = key;
 };
 for (const k of m.knobs) {
  const [name, why] = KNOBS[k.key] || [k.key, ''], range = span(lang, k.min, k.max, k.unit);
  const value = h('span', {class: 'ht-now'}), row = h('div', {class: 'ht-knob', 'data-knob': k.key});
  const refresh = () => { value.textContent = shown(k, now(k)); row.classList.toggle('changed', v[`value:${k.key}`] !== cur(k) || v[`auto:${k.key}`] !== m[`auto:${k.key}`]); };
  // The name and value open the setting's screen; so does the chevron at the end (one stop for the keyboard).
  opens[k.key] = h('button', {type: 'button', class: 'ht-open', 'data-open': k.key, on: {click: () => show(k.key)}}, h('span', {class: 'ht-name', text: t(name)}), value);
  row.append(opens[k.key]);
  const chevron = h('button', {type: 'button', class: 'ht-chevron', tabindex: '-1', 'aria-hidden': 'true', on: {click: () => show(k.key)}}, kit.icon('chevron-right', {size: 20}));
  // Automatic or yours, in the row itself and on the setting's own screen: one value, two switches that follow each other.
  const twins = [];
  let own = null;
  const automatic = () => {
   let api;
   const word = k.standard_value ? 'Back to default' : 'Automatic';
   const el = ctx.field(o => (api = kit.fields.toggle(o)), `auto:${k.key}`, {label: t(word), help: kit.together(t('Now: {value}', {value: shown(k, cur(k))})),
    onChange: on => { for (const x of twins) if (x !== api) x.value = on; if (own) own.hidden = on === true; refresh(); }});
   el.querySelector('input')?.setAttribute('aria-label', `${t(name)}: ${t(word)}`);
   twins.push(api);
   return el;
  };
  if (k.automatic_knob && !k.standard_value) row.append(h('div', {class: 'ht-auto'}, automatic()));
  row.append(chevron);
  const sub = h('div', {class: 'ht-sub', 'data-sub': k.key, hidden: true},
   kit.button(t('Comfort and boiler care'), () => show(null), 'text', {icon: 'chevron-left', 'data-back-care': ''}));
  const fields = [];
  if (k.automatic_knob) fields.push(automatic());
  own = ctx.field('stepper', `value:${k.key}`, {label: k.automatic_knob ? t('Your value') : t('Value'), unit: k.unit, step: k.step, min: k.min, max: k.max,
   help: kit.together(t('Possible: {range}. Standard value: {standard}.', {range, standard: shown(k, k.standard)})), onChange: refresh});
  own.hidden = k.automatic_knob && v[`auto:${k.key}`] === true;
  fields.push(own);
  sub.append(kit.card({title: t(name), cls: 'form'}, h('p', {class: 'help ht-why', text: t(why)}), h('div', {class: 'fields'}, ...fields)));
  subs[k.key] = sub;
  refresh();
  (k.automatic_knob && !k.standard_value ? rows.auto : rows.fixed).push(row);
 }
 const yours = m.knobs.some(k => k.automatic_knob && m[`auto:${k.key}`] === false);
 const actions = h('div', {class: 'ht-actions'},
  yours ? kit.button(t('Clear my values'), () => ctx.act({action: 'auto_all'}, {title: t('Clear my values?'),
   text: t('Your own values are dropped. The fixed settings keep their values.'),
   confirm: t('Clear my values')}), 'outlined', {'data-action': 'auto_all', disabled: ctx.readOnly}) : null,
  kit.button(t('Back to start values'), () => ctx.act({action: 'reset'}, {title: t('Back to start values?'),
   text: t('All these settings go back to their start values. What the Hub learned about your rooms stays.'),
   confirm: t('Back to start values'), danger: true}), 'danger', {'data-action': 'reset', disabled: ctx.readOnly}));
 listView.append(
  kit.card({title: t('Set by the Hub itself'), summary: t('The Hub adjusts these itself, at most one small step a day.'), data: {group: 'auto'}}, h('div', {class: 'ht-knobs'}, ...rows.auto)),
  rows.fixed.length ? kit.card({title: t('Fixed settings'), data: {group: 'fixed'}}, h('div', {class: 'ht-knobs'}, ...rows.fixed)) : null, actions);
 subView.append(...Object.values(subs));
 // A field the save refused opens its screen; otherwise the screen that was open on this page stays open.
 const invalid = Object.keys(subs).find(key => subs[key].querySelector('.field.invalid'));
 const open = invalid || (careOpen.values === v ? careOpen.key : null);
 if (careOpen.values !== v) { careOpen.values = null; careOpen.key = null; }
 listView.hidden = !!open;
 for (const [key, el] of Object.entries(subs)) el.hidden = key !== open;
 if (open) { careOpen.values = v; careOpen.key = open; }
 return h('div', {class: 'ht-care'}, listView, subView);
}

// A radiator group with its own pump on the manifolds' list (decision 7): its three fields of 1.4.12, as on #heating/circuits; `note`:
// what the manifolds' part says above them (V17: an empty group).
function radiatorCard(ctx, r, note) {
 const {kit, t} = ctx;
 return kit.card({title: r.name || t('Radiator group'), icon: 'radiator', cls: 'form', summary: (r.rooms || []).join(', ') || null, data: {circuit: r.id}}, note || null, kit.h('div', {class: 'fields'},
  ctx.field('toggle', `control:${r.id}`, {label: t('Pump control by the Hub'), help: t('The Hub switches the pump itself while it controls the boiler.'),
   more: t('On: the Hub switches the pump on and off itself, but only while it controls the boiler. Off: it only shows what it would do.')}),
  ctx.field('stepper', `max_supply_c:${r.id}`, {label: t('Highest water temperature to the radiators'), unit: '°C', step: 1, min: 30, max: 70}),
  ctx.field('stepper', `run_on_max_minutes:${r.id}`, {label: t('Pump keeps running at most (minutes)'), step: 1, min: 0, max: 120, help: t('30 minutes is usual. The Hub must be able to measure the water going out and coming back.')})));
}
// 1.4.13: the manifolds' screens are the part's; they get the section's learn block and radiator card.
const manifoldScreen = draw => ctx => draw({...ctx, learnBlock: c => learnBlock(ctx, c), radiatorCard: (r, note) => radiatorCard(ctx, r, note)});
const SCREENS = {flow, limits, circuits, care, manifolds: ctx => manifoldScreen(manifoldPart.manifoldList)(ctx), manifold: ctx => manifoldScreen(manifoldPart.manifoldForm)(ctx),
 water: ctx => waterPart.water(ctx)};
// 1.4.5 (HA-PANEL-145, the module budget): Boiler settings is its own module (emthera-settings-heating_boiler.js), loaded
// with this one; this section registers once its part is here, with the part's texts and errors, so no screen draws
// before it can. A part that does not load leaves the section unloaded, as a section module that does not load.
const PARTS = ['heating_boiler', 'heating_manifold', 'heating_water'];
let boilerSettings = null, manifoldPart = null, waterPart = null, registered = false, sayNow = key => key;
function register() {
 const parts = PARTS.map(name => window.OpenThermostatSettingsParts?.[name]);
 if (registered || parts.some(part => !part)) return;
 registered = true;
 window.removeEventListener('openthermostat-settings-part', register);
 ({boilerSettings} = parts[0]);
 manifoldPart = parts[1];
 waterPart = parts[2];
 const texts = {nl: Object.assign({}, TEXTS.nl, ...parts.map(part => part.texts.nl))};
 const errors = Object.assign({}, ERRORS, ...parts.map(part => part.errors));
 for (const part of parts) part.useErrors?.(errors);
 (window.OpenThermostatSettingsSections ||= []).push(['heating', {
 // ronde 4 (V13): the old address #heating/circuits on a Hub with the manifolds' form shows the manifolds under their own title
 title: (model, item) => (item === 'manifold' || model?.screen === 'manifolds' ? 'Manifold'
  : item === 'manifold/new' ? 'New manifold' : String(item).startsWith('manifold/') ? manifoldTitle(model)
   : item === 'circuits' && manifolds(model?.circuits) ? 'Manifold' : TITLES[item] || 'Heating and boiler'),
 // A manifold's form goes back to the list of the manifolds.
 parent: item => (String(item).startsWith('manifold/') ? {route: '#heating/manifold', label: 'Manifold'} : null),
 // After a new manifold or a removal: the list of the manifolds.
 saved: (model, item) => (item === 'manifold/new' || (String(item).startsWith('manifold/') && model?.removed) ? '#heating/manifold' : null),
 // F-2a: the introduction of the pump circuits is about the pump switch of an old circuit; a screen of manifolds only does not carry it.
 subtitle: (model, item) => (model?.screen === 'manifolds' || (item === 'circuits' && model?.circuits?.length && model.circuits.every(c => c.slim)) ? null : SUBTITLES[item] || null),
 texts,
 errors,
 cards: true,
 values,
 done: (sent, before, t, after) => (after?.screen === 'limits' ? raisedAdvice(before, after, t) : null),
 doneActs: true,
 toSave: (v, m) => (m.screen === 'manifold' ? manifoldPart.formRequest(v, m, sayNow) : m.screen === 'limits' && warnings(v, m).length ? {...v, confirmed: true} : v),
 // V14: an old circuit's earlier answer stands until its form is saved: Save without a change (the bar says nothing of a change).
 unsaved: m => m.screen === 'manifold' && !!manifoldPart.oldNotice(m),
 // ronde 8 (S2): the Hub would remove a manifold nobody named: its one question
 wouldGo: (...a) => manifoldPart.wouldGo(...a),
 confirm: (v, m, ctx) => {
  const found = m.screen === 'limits' ? warnings(v, m) : [];
  return found.length ? {title: ctx.t('Keep this highest water temperature?'), text: found.map(([key, values]) => ctx.t(key, values)).join(' '),
   confirm: ctx.t('Save this maximum')} : null;
 },
 // The style of this section goes first; Boiler settings draws itself (its dialogs hang on this element, not on what it redraws).
 render: ctx => {
  const {h} = ctx.kit, screen = ctx.model.screen || 'list', root = h('div', {class: 'ot-heating', 'data-screen': screen}, h('style', {text: CSS + manifoldPart.css + waterPart.css}));
  sayNow = ctx.t;
  root.append(screen === 'boiler' ? boilerSettings(ctx, root) : (SCREENS[screen] || list)(ctx));
  return root;
 }
}]);
}
window.addEventListener('openthermostat-settings-part', register);
register();
