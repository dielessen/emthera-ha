/* Heating and boiler, part Manifold (1.4.13, MANIFOLD-HA deel 3; EISEN-VERDELER-IN-HOME-ASSISTANT-1413 H1 to H9): on a Hub with the
   feature manifolds.v1 the row "Manifold" of Heating and boiler opens the list of the manifolds of the floor heating (#heating/manifold),
   and each manifold its form (#heating/manifold/<id>; a new one #heating/manifold/new): the same fields, in the same order and with
   the same words as the Hub's own page (data/html/floor-manifold.js). Home Assistant draws, the Hub decides: what may be chosen,
   whether "switch on" and "The Hub learns the valve" may, what a save or a removal brings and whether a manifold can be added all
   come from the Hub's answer (GET /config/manifolds, manifold_form.py), and every change is ONE request with the Hub's version,
   built here as the Hub's page builds it (floor.js request) and sent by the backend as it is. A refusal is said in the Hub's
   words (docs/modern-thermostat/manifold-refusals.json, word for word: test_manifold_panel.py); a change made meanwhile is read
   again with what was typed kept (the Hub's sentence says so). Loaded by the panel with the other section modules
   (settings.SECTION_MODULES); it hands its screens to its section through window.OpenThermostatSettingsParts. */
const TEXTS = {
 nl: {
  'The Hub refused this. Reload the page and try again.': 'De Hub weigerde dit. Laad de pagina opnieuw en probeer het nog eens.',
  'The manifolds were changed in the meantime. What you entered is still there: check it and save again.': 'De verdelers zijn intussen veranderd. Je invulling staat er nog: controleer en sla opnieuw op.',
  'The chosen manifold is no longer there. Reload the page.': 'De gekozen verdeler is er niet meer. Laad de pagina opnieuw.',
  'Only a room with floor heating can be on a manifold. Reload the page.': 'Alleen een ruimte met vloerverwarming kan aan een verdeler hangen. Laad de pagina opnieuw.',
  'A room can be on one manifold only.': 'Een ruimte kan maar aan één verdeler hangen.',
  'A manifold takes at most eight rooms.': 'Een verdeler kan hoogstens acht ruimtes aan.',
  'The Hub takes at most two manifolds.': 'De Hub kan hoogstens twee verdelers aan.',
  'Use a name of at most 32 bytes (letters with accents count as two), without quotes or backslashes.': 'Gebruik een naam van hoogstens 32 bytes (letters met accenten tellen dubbel), zonder aanhalingstekens of backslashes.',
  'Choose the valve, the probe and the plug.': 'Kies de kraan, de sonde en de plug.',
  'Choose a highest temperature from 30 to 50 °C.': 'Kies een hoogste temperatuur van 30 tot 50 °C.',
  'The highest temperature in the manifold is at most 50 °C.': 'De hoogste temperatuur in de verdeler is hoogstens 50 °C.',
  'Choose at least one room for this manifold.': 'Kies minstens één ruimte voor deze verdeler.',
  'This probe is no longer listed. Reload the page.': 'Deze sonde staat er niet meer bij. Laad de pagina opnieuw.',
  'Choose a probe that is not in use for something else.': 'Kies een sonde die nergens anders voor gebruikt wordt.',
  'The Pill has no free place for this probe.': 'De Pill heeft geen vrije plek voor deze sonde.',
  'Not every part answers yet.': 'Nog niet alle delen antwoorden.',
  'The Hub does not control the boiler yet. The manifold can be switched on once it does.': 'De Hub regelt de ketel nog niet. De verdeler kan aan zodra hij dat doet.',
  'Learning the valve needs a manifold in use with a valve, a probe and a plug that the Hub switches.': 'Voor het leren van de kraan heeft de verdeler een kraan, een sonde en een plug nodig die de Hub schakelt, en moet hij in gebruik zijn.',
  'Another manifold already uses this plug.': 'Een andere verdeler gebruikt deze plug al.',
  'Another manifold already uses this valve.': 'Een andere verdeler gebruikt deze kraan al.',
  'This plug is no longer in the Shelly devices. Reload the page.': 'Deze plug staat niet meer bij de Shelly-apparaten. Laad de pagina opnieuw.',
  'This valve is no longer listed at its BLU Gateway. Reload the page.': 'Deze kraan staat niet meer bij zijn BLU Gateway. Laad de pagina opnieuw.',
  'Another manifold already uses this probe.': 'Een andere verdeler gebruikt deze sonde al.',
  'This probe cannot be the manifold\'s probe. Choose another probe.': 'Deze sonde kan niet de sonde van de verdeler zijn. Kies een andere sonde.',
  'With a manifold in use, the Hub switches the pump. If you do not want that, choose Without a smart manifold for its rooms.': 'Bij een verdeler die in gebruik is, schakelt de Hub de pomp. Wil je dat niet, kies dan Zonder slimme verdeler voor zijn ruimtes.',
  'A room uses this valve as a radiator valve. Choose another valve or take it out of that room first.': 'Een ruimte gebruikt deze kraan als radiatorkraan. Kies een andere kraan of haal hem eerst uit die ruimte.',
  'The valve has not reported yet. Wait until it reports, then try again.': 'De kraan heeft zich nog niet gemeld. Wacht tot hij zich meldt en probeer het dan opnieuw.',
  'Open the valve first (at least 40 %); then the Hub can learn it.': 'Zet de kraan eerst open (minstens 40 %); dan kan de Hub hem leren kennen.',
  'The Hub has no room for this manifold. Use shorter names, or remove a Shelly device you no longer use.': 'De Hub heeft geen ruimte voor deze verdeler. Gebruik kortere namen, of haal een Shelly-apparaat weg dat je niet meer gebruikt.',
  'The Hub could not confirm the save. Reload the page and check.': 'De Hub kon het opslaan niet bevestigen. Laad de pagina opnieuw en controleer.',
  'Meanwhile something about the manifolds was changed elsewhere. Nothing was saved. Reload the page.': 'Intussen is er ergens anders iets aan de verdelers veranderd. Er is niets opgeslagen. Laad de pagina opnieuw.',
  'This screen no longer matched the Hub. Nothing was saved. Reload the page.': 'Dit scherm klopte niet meer met de Hub. Er is niets opgeslagen. Laad de pagina opnieuw.',
  'Nothing was saved.': 'Er is niets opgeslagen.',
  'manifold \'{name}\'': 'verdeler \'{name}\'',
  'radiator group \'{name}\'': 'radiatorgroep \'{name}\'',
  'the radiator group': 'de radiatorgroep',
  'Remove {what}?': '{what} verwijderen?',
  '{rooms} leaves this manifold. Then no room is on it any more.': '{rooms} gaat van deze verdeler af. Dan hangt er geen ruimte meer aan.',
  '{rooms} leaves this radiator group. Then no room is on it any more.': '{rooms} gaat van deze radiatorgroep af. Dan hangt er geen ruimte meer aan.',
  'This is the last room on {what}. The manifold is then removed too.': 'Dit is de laatste ruimte op {what}. De verdeler wordt dan ook verwijderd.',
  '{a} and {b}': '{a} en {b}',
  'In use.': 'In gebruik.',
  'Choose the valve on the manifold.': 'Kies de kraan op de verdeler.',
  'Choose the probe in the manifold.': 'Kies de sonde in de verdeler.',
  'Choose the plug of the pump.': 'Kies de plug van de pomp.',
  'The valve does not report yet: {why}': 'De kraan meldt zich nog niet: {why}',
  'The probe does not report yet: {why}': 'De sonde meldt zich nog niet: {why}',
  'The plug does not report yet: {why}': 'De plug meldt zich nog niet: {why}',
  'The Hub takes at most two manifolds: there is no room for a new one.': 'De Hub kan hoogstens twee verdelers aan: er is geen plek voor een nieuwe.',
  'The Hub takes two groups with their own pump, and one is a radiator group: there is no room for a second manifold.': 'De Hub kan twee groepen met een eigen pomp aan, en één daarvan is een radiatorgroep: er is geen plek voor een tweede verdeler.',
  'No room with floor heating is free. Choose Floor heating at a room first, without a smart manifold.': 'Er is geen ruimte met vloerverwarming vrij. Kies eerst bij een ruimte vloerverwarming, zonder slimme verdeler.',
  'A new manifold needs a free valve, probe and plug. Add the missing one at the Shelly devices first.': 'Een nieuwe verdeler heeft een vrije kraan, sonde en plug nodig. Voeg wat ontbreekt eerst toe bij de Shelly-apparaten.',
  'in manifold {name}': 'in verdeler {name}',
  'measures the boiler\'s water': 'meet het water van de ketel',
  'measures the return of floor loop {n}': 'meet de retour van vloergroep {n}',
  'This manifold also had a probe on the return; the Hub no longer uses it after you save.': 'Deze verdeler had ook een sonde op de retour; de Hub gebruikt die niet meer na het opslaan.',
  'This manifold also switched the pump on from water of {n} °C; that ends when you save.': 'Deze verdeler zette de pomp ook aan vanaf water van {n} °C; dat vervalt na het opslaan.',
  'Your earlier answer about a maximum thermostat is no longer kept after you save.': 'Je eerdere antwoord over een maximaalthermostaat wordt na het opslaan niet meer bewaard.',
  'The pump of this manifold goes off within half an hour, and then the floor stays cold. If you want the floor to be warm, take away the smart plug between the pump and the socket. If the pump had its own pump switch, connect the pump to it again.': 'De pomp van deze verdeler gaat binnen een half uur uit, en dan blijft de vloer koud. Wil je dat de vloer warm wordt, haal dan de slimme plug tussen de pomp en het stopcontact weg. Had de pomp een eigen pompschakelaar, sluit de pomp daar dan weer op aan.',
  'The Hub no longer controls the pump of this manifold: that pump goes on within half an hour and stays on. You do not need to do anything.': 'De Hub regelt de pomp van deze verdeler niet meer: die pomp gaat binnen een half uur aan en blijft aan. Je hoeft niets te doen.',
  'Until you switch the manifold on, the Hub does not switch its pump\'s plug: the plug switches the pump on within half an hour and leaves it on.': 'Tot je de verdeler aanzet, schakelt de Hub de plug van de pomp niet: de plug zet de pomp binnen een half uur aan en laat hem aan.',
  'If the Hub drops out, the pump goes off within half an hour and the floor stays cold until the Hub is back.': 'Valt de Hub weg, dan gaat de pomp binnen een half uur uit en blijft de vloer koud tot de Hub terug is.',
  'Manifold': 'Verdeler',
  'Manifold {n}': 'Verdeler {n}',
  'Name of the manifold': 'Naam van de verdeler',
  'Valve on the manifold': 'Kraan op de verdeler',
  'Choose a valve': 'Kies een kraan',
  'Probe in the manifold': 'Sonde in de verdeler',
  'Choose a probe': 'Kies een sonde',
  'Plug of the pump': 'Plug van de pomp',
  'Choose a plug': 'Kies een plug',
  'Is your valve, probe or plug not listed?': 'Staat je kraan, sonde of plug er niet bij?',
  'Open the Shelly devices': 'Open de Shelly-apparaten',
  'Stored is {n} °C. A manifold now takes at most 50 °C: choose 50 or lower to save.': 'Opgeslagen is {n} °C. Een verdeler kan nu hoogstens 50 °C: kies 50 of lager om op te slaan.',
  'A maximum thermostat at the pump remains advisable.': 'Een maximaalthermostaat bij de pomp blijft aan te raden.',
  'If the Hub drops out, the plug switches the pump back on by itself within half an hour.': 'Valt de Hub weg, dan zet de plug de pomp binnen een half uur zelf weer aan.',
  'Everything is mounted: switch on': 'Alles is gemonteerd: zet aan',
  'Not yet mounted.': 'Nog niet gemonteerd.',
  'The Hub does not watch the highest water temperature of this manifold yet. The boiler\'s water can be up to {max} °C. The number below at \'Highest temperature in the manifold\' only counts once you tap Save. Choose what your floor can take.': 'De Hub let nog niet op de hoogste watertemperatuur van deze verdeler. Het water van de ketel kan tot {max} °C warm zijn. Het getal dat hieronder bij \'Hoogste temperatuur in de verdeler\' staat, geldt pas als je op Opslaan tikt. Kies wat je vloer aankan.',
  'The Hub now asks the boiler for water up to {max} °C for this floor. The number below at \'Highest temperature in the manifold\' only counts once you tap Save.': 'De Hub vraagt de ketel voor deze vloer nu water tot {max} °C. Het getal dat hieronder bij \'Hoogste temperatuur in de verdeler\' staat, geldt pas als je op Opslaan tikt.',
  'All parts answer.': 'Alle delen antwoorden.',
  'Rooms on this manifold': 'Ruimtes op deze verdeler',
  'The manifold is removed when the last room leaves it.': 'De verdeler wordt verwijderd als de laatste ruimte eraf gaat.',
  'Remove manifold': 'Verdeler verwijderen',
  'The rooms stay set to floor heating.': 'De ruimtes blijven ingesteld op vloerverwarming.',
  'The Hub then no longer watches the highest water temperature of this manifold ({limit} °C).': 'De Hub let dan niet meer op de hoogste watertemperatuur van deze verdeler ({limit} °C).',
  'The Hub then no longer watches the highest water temperature of this manifold.': 'De Hub let dan niet meer op de hoogste watertemperatuur van deze verdeler.',
  'The water from the boiler can be up to {max} °C.': 'Het water van de ketel kan tot {max} °C warm zijn.',
  'If your floor cannot take that, keep the manifold.': 'Kan je vloer daar niet tegen, laat de verdeler dan staan.',
  'If you save this, the Hub no longer switches the old plug. It goes off within half an hour. Connect the pump to the new plug afterwards.': 'Sla je dit op, dan schakelt de Hub de oude plug niet meer. Die gaat binnen een half uur uit. Sluit de pomp daarna aan op de nieuwe plug.',
  'If you save this, the Hub no longer switches the old plug. It goes on within half an hour and stays on. Connect the pump to the new plug afterwards.': 'Sla je dit op, dan schakelt de Hub de oude plug niet meer. Die gaat binnen een half uur aan en blijft aan. Sluit de pomp daarna aan op de nieuwe plug.',
  'Remove {what}?': '{what} verwijderen?',
  '{what} is removed.': '{what} is verwijderd.',
  '{rooms} leave this manifold. Then no room is on it any more.': '{rooms} gaan van deze verdeler af. Dan hangt er geen ruimte meer aan.',
  '{rooms} leave this radiator group. Then no room is on it any more.': '{rooms} gaan van deze radiatorgroep af. Dan hangt er geen ruimte meer aan.',
  'Remove {what} and {what2}?': '{what} en {what2} verwijderen?',
  '{rooms} leaves {what}. Then no room is on it any more.': '{rooms} gaat van {what} af. Dan hangt er geen ruimte meer aan.',
  '{rooms} leave {what}. Then no room is on it any more.': '{rooms} gaan van {what} af. Dan hangt er geen ruimte meer aan.',
  'Yes, remove both': 'Ja, allebei verwijderen',
  'No, keep them': 'Nee, laat ze staan',
  'If you save this, {what} is removed too, because this is the last room on it.': 'Sla je dit op, dan wordt ook {what} verwijderd, want dit is de laatste ruimte eraan.',
  'The pump of this manifold then goes off within half an hour, and then the floor stays cold.': 'De pomp van deze verdeler gaat daarna binnen een half uur uit, en dan blijft de vloer koud.',
  'The Hub then no longer controls the pump of this manifold: that pump goes on within half an hour and stays on.': 'De Hub regelt de pomp van deze verdeler dan niet meer: die pomp gaat binnen een half uur aan en blijft aan.',
  'The pump of these radiators then goes off within half an hour, and then these radiators stay cold.': 'De pomp van deze radiatoren gaat daarna binnen een half uur uit, en dan blijven deze radiatoren koud.',
  'The Hub then no longer controls the pump of these radiators: that pump goes on within half an hour and stays on.': 'De Hub regelt de pomp van deze radiatoren dan niet meer: die pomp gaat binnen een half uur aan en blijft aan.',
  'The pump of these radiators goes off within half an hour, and then these radiators stay cold. If you want the radiators to be warm, take away the smart plug between the pump and the socket.': 'De pomp van deze radiatoren gaat binnen een half uur uit, en dan blijven deze radiatoren koud. Wil je dat de radiatoren warm worden, haal dan de slimme plug tussen de pomp en het stopcontact weg.',
  'The Hub no longer controls the pump of these radiators: that pump goes on within half an hour and stays on. You do not need to do anything.': 'De Hub regelt de pomp van deze radiatoren niet meer: die pomp gaat binnen een half uur aan en blijft aan. Je hoeft niets te doen.',
  'Yes, remove it': 'Ja, verwijderen',
  'No, keep it': 'Nee, laat hem staan',
  'Add manifold': 'Verdeler toevoegen',
  'Valve {n}': 'Kraan {n}',
  'probe {n}': 'sonde {n}',
  'The BLU Gateway does not answer.': 'De BLU Gateway antwoordt niet.',
  'Waiting for a report': 'Wacht op een melding',
  'Reports': 'Meldt zich',
  'Silent since {time}': 'Meldt zich niet sinds {time}',
  'Not paired with the gateway': 'Niet gekoppeld aan de gateway',
  'Not found at the gateway': 'Niet gevonden bij de gateway',
  'The Pill does not answer. Does it have power?': 'De Pill antwoordt niet. Heeft hij stroom?',
  'Waiting for a reading': 'Wacht op een meting',
  'Measures {t} now': 'Meet nu {t}',
  'Not found on The Pill': 'Niet gevonden op The Pill',
  'No reading': 'Geen meting',
  'Waiting for the first answer': 'Wacht op het eerste antwoord',
  'Connected': 'Verbonden',
  'pump on': 'pomp aan',
  'pump off': 'pomp uit',
  'Not reachable since {time}': 'Niet bereikbaar sinds {time}',
  'Another device answers at its address': 'Op zijn adres antwoordt een ander apparaat',
  'The password is not accepted': 'Het wachtwoord wordt niet geaccepteerd',
  'The plug reports an error': 'De plug meldt een fout',
  'The manifolds could not be loaded. Reload the page.': 'De verdelers konden niet worden geladen. Laad de pagina opnieuw.',
  'The Hub did not answer. The change is not on the Hub. Try again.': 'De Hub antwoordde niet. De wijziging staat niet op de Hub. Probeer het opnieuw.',
  'The Hub did not answer. Whether the change is on the Hub is not known. Reload the page and check.': 'De Hub antwoordde niet. Of de wijziging op de Hub staat, is niet bekend. Laad de pagina opnieuw en controleer.',
  'A newer change of the manifolds went first. This one was not saved.': 'Een nieuwere wijziging van de verdelers ging voor. Deze is niet opgeslagen.',
  'Update the Hub to set up the manifold here.': 'Werk de Hub bij om de verdeler hier in te stellen.',
  'The Hub could not be reached. Nothing was saved.': 'De Hub was niet bereikbaar. Er is niets opgeslagen.',
  'No room is on this manifold yet. Choose it at the room.': 'Er hangt nog geen ruimte aan deze verdeler. Kies hem bij de ruimte.',
  'No room is on this radiator group any more.': 'Er hangt geen ruimte meer aan deze radiatorgroep.',
  'The pump does not run for warmth now. It still runs for a short time now and then.': 'De pomp draait nu niet voor warmte. Hij draait nog wel af en toe even.',
  'You can remove it on the Hub\'s page.': 'Verwijderen kan op de pagina van de Hub.',
  'The room is saved, the floor heating is not.': 'De ruimte is opgeslagen, de vloerverwarming niet.',
  'The room is saved, the floor heating is not. The Hub could not be reached.': 'De ruimte is opgeslagen, de vloerverwarming niet. De Hub was niet bereikbaar.',
  'The room is saved, the floor heating is not. The Hub did not answer. Try again.': 'De ruimte is opgeslagen, de vloerverwarming niet. De Hub antwoordde niet. Probeer het opnieuw.',
  'The room is saved. Whether the floor heating is saved too is not known. Reload the page and check.': 'De ruimte is opgeslagen. Of de vloerverwarming ook is opgeslagen, is niet bekend. Laad de pagina opnieuw en controleer.',
  'Highest temperature in the manifold': 'Hoogste temperatuur in de verdeler',
  '30 to 50 °C.': '30 tot 50 °C.'}};
// The Hub's sentences (docs/modern-thermostat/manifold-refusals.json), word for word: the codes of a refusal, why something may not,
// what a save no longer keeps and what the plug does afterwards (test_manifold_panel.py holds them to that file).
// Every refusal of the Hub in its own words (docs/modern-thermostat/manifold-refusals.json, word for word: test_manifold_panel.py),
// as mf_<code>; then what Home Assistant says itself (no code of the Hub): a write without an answer read again (H5), a write
// replaced by a newer one while it waited for a free web session, a Hub without the form (H6), the manifolds not read, the Hub
// not reached; and a code this release does not know: the Hub's general sentence (the code goes to the log).
const ERRORS = {
 mf_invalid_json: 'The Hub refused this. Reload the page and try again.',
 mf_unknown_field: 'The Hub refused this. Reload the page and try again.',
 mf_invalid_request: 'The Hub refused this. Reload the page and try again.',
 mf_manifolds_changed: 'The manifolds were changed in the meantime. What you entered is still there: check it and save again.',
 mf_unknown_manifold: 'The chosen manifold is no longer there. Reload the page.',
 mf_duplicate_circuit: 'The Hub refused this. Reload the page and try again.',
 mf_manifold_room_not_floor: 'Only a room with floor heating can be on a manifold. Reload the page.',
 mf_duplicate_circuit_room: 'A room can be on one manifold only.',
 mf_invalid_circuit_rooms: 'A manifold takes at most eight rooms.',
 mf_invalid_circuits: 'The Hub takes at most two manifolds.',
 mf_invalid_manifold_name: 'Use a name of at most 32 bytes (letters with accents count as two), without quotes or backslashes.',
 mf_manifold_needs_parts: 'Choose the valve, the probe and the plug.',
 mf_invalid_max_supply: 'Choose a highest temperature from 30 to 50 °C.',
 mf_manifold_above_limit: 'The highest temperature in the manifold is at most 50 °C.',
 mf_manifold_needs_room: 'Choose at least one room for this manifold.',
 mf_unknown_circuit_probe: 'This probe is no longer listed. Reload the page.',
 mf_manifold_probe_busy: 'Choose a probe that is not in use for something else.',
 mf_manifold_probe_no_place: 'The Pill has no free place for this probe.',
 mf_manifold_parts_not_reporting: 'Not every part answers yet.',
 mf_manifold_hub_not_controlling: 'The Hub does not control the boiler yet. The manifold can be switched on once it does.',
 mf_valve_learn_needs_parts: 'Learning the valve needs a manifold in use with a valve, a probe and a plug that the Hub switches.',
 mf_duplicate_pump: 'Another manifold already uses this plug.',
 mf_duplicate_manifold_valve: 'Another manifold already uses this valve.',
 mf_unknown_pump_device: 'This plug is no longer in the Shelly devices. Reload the page.',
 mf_unknown_manifold_valve: 'This valve is no longer listed at its BLU Gateway. Reload the page.',
 mf_duplicate_circuit_probe: 'Another manifold already uses this probe.',
 mf_duplicate_probe_role: 'Another manifold already uses this probe.',
 mf_invalid_circuit_probe: 'This probe cannot be the manifold\'s probe. Choose another probe.',
 mf_manifold_pump_not_switched: 'With a manifold in use, the Hub switches the pump. If you do not want that, choose Without a smart manifold for its rooms.',
 mf_invalid_valve_learn: 'The Hub refused this. Reload the page and try again.',
 mf_manifold_valve_in_room: 'A room uses this valve as a radiator valve. Choose another valve or take it out of that room first.',
 mf_valve_learn_needs_report: 'The valve has not reported yet. Wait until it reports, then try again.',
 mf_valve_learn_valve_not_open: 'Open the valve first (at least 40 %); then the Hub can learn it.',
 mf_record_too_large: 'The Hub has no room for this manifold. Use shorter names, or remove a Shelly device you no longer use.',
 mf_save_unconfirmed: 'The Hub could not confirm the save. Reload the page and check.',
 mf_manifold_would_go: 'Meanwhile something about the manifolds was changed elsewhere. Nothing was saved. Reload the page.',
 mf_manifold_left_out: 'This screen no longer matched the Hub. Nothing was saved. Reload the page.',
 mf_no_answer_not_saved: 'The Hub did not answer. The change is not on the Hub. Try again.',
 mf_no_answer_unknown: 'The Hub did not answer. Whether the change is on the Hub is not known. Reload the page and check.',
 mf_superseded: 'A newer change of the manifolds went first. This one was not saved.',
 mf_update_required: 'Update the Hub to set up the manifold here.',
 mf_unreadable: 'The manifolds could not be loaded. Reload the page.',
 e32_unreachable: 'The Hub could not be reached. Nothing was saved.',
 mf_refused: 'The Hub refused this. Reload the page and try again.',
 mf_declined: 'Nothing was saved.'};
const SWITCH_ON = {
 in_use: 'In use.',
 needs_valve: 'Choose the valve on the manifold.',
 needs_probe: 'Choose the probe in the manifold.',
 needs_plug: 'Choose the plug of the pump.',
 valve_not_reporting: 'The valve does not report yet: {why}',
 probe_not_reporting: 'The probe does not report yet: {why}',
 plug_not_reporting: 'The plug does not report yet: {why}',
 hub_not_controlling: 'The Hub does not control the boiler yet. The manifold can be switched on once it does.'};
const LEARN_SWITCH = {
 not_in_use: 'Learning the valve needs a manifold in use with a valve, a probe and a plug that the Hub switches.',
 needs_parts: 'Learning the valve needs a manifold in use with a valve, a probe and a plug that the Hub switches.'};
const ADD = {
 no_slot: 'The Hub takes at most two manifolds: there is no room for a new one.',
 no_slot_radiator_group: 'The Hub takes two groups with their own pump, and one is a radiator group: there is no room for a second manifold.',
 no_free_room: 'No room with floor heating is free. Choose Floor heating at a room first, without a smart manifold.',
 no_parts: 'A new manifold needs a free valve, probe and plug. Add the missing one at the Shelly devices first.'};
const BUSY = {
 manifold: 'in manifold {name}',
 boiler: 'measures the boiler\'s water',
 loop: 'measures the return of floor loop {n}'};
const DROPS = {
 return_probe: 'This manifold also had a probe on the return; the Hub no longer uses it after you save.',
 min_supply: 'This manifold also switched the pump on from water of {n} °C; that ends when you save.',
 limiter: 'Your earlier answer about a maximum thermostat is no longer kept after you save.'};
// Ronde 8 (Z1 to Z5; V13 after the reading test): the Hub's words of a removal: a circuit in a sentence and the question when the Hub
// would remove one nobody named (manifold-refusals.json what, would_go; word for word: test_manifold_round8.py).
const WHAT = {
 manifold: 'manifold \'{name}\'',
 manifold_own: '\'{name}\'',
 radiators: 'radiator group \'{name}\'',
 radiators_unnamed: 'the radiator group'};
const WOULD_GO = {
 question: 'Remove {what}?',
 manifold: '{rooms} leaves this manifold. Then no room is on it any more.',
 radiators: '{rooms} leaves this radiator group. Then no room is on it any more.',
 last_room: 'This is the last room on {what}. The manifold is then removed too.',
 removed: '{what} is removed.',
 manifold_many: '{rooms} leave this manifold. Then no room is on it any more.',
 radiators_many: '{rooms} leave this radiator group. Then no room is on it any more.',
 two_question: 'Remove {what} and {what2}?',
 two_room: '{rooms} leaves {what}. Then no room is on it any more.',
 two_room_many: '{rooms} leave {what}. Then no room is on it any more.',
 two_yes: 'Yes, remove both',
 two_no: 'No, keep them',
 last_room_save: 'If you save this, {what} is removed too, because this is the last room on it.'};
const PLUG = {
 off: 'The pump of this manifold goes off within half an hour, and then the floor stays cold. If you want the floor to be warm, take away the smart plug between the pump and the socket. If the pump had its own pump switch, connect the pump to it again.',
 on: 'The Hub no longer controls the pump of this manifold: that pump goes on within half an hour and stays on. You do not need to do anything.',
 idle: 'Until you switch the manifold on, the Hub does not switch its pump\'s plug: the plug switches the pump on within half an hour and leaves it on.',
 rest_off: 'If the Hub drops out, the pump goes off within half an hour and the floor stays cold until the Hub is back.'};
// Ronde 8, the slot (V2, V8; V13: the pump of this manifold, of these radiators): before a removal one sentence of what the pump does;
// after it the full sentence (PLUG; a radiator group: RADIATOR_PLUG), in the message where the user is then (manifold-refusals.json
// plug_before, radiator_plug).
const PLUG_BEFORE = {
 off: 'The pump of this manifold then goes off within half an hour, and then the floor stays cold.',
 on: 'The Hub then no longer controls the pump of this manifold: that pump goes on within half an hour and stays on.',
 radiators_off: 'The pump of these radiators then goes off within half an hour, and then these radiators stay cold.',
 radiators_on: 'The Hub then no longer controls the pump of these radiators: that pump goes on within half an hour and stays on.'};
const RADIATOR_PLUG = {
 off: 'The pump of these radiators goes off within half an hour, and then these radiators stay cold. If you want the radiators to be warm, take away the smart plug between the pump and the socket.',
 on: 'The Hub no longer controls the pump of these radiators: that pump goes on within half an hour and stays on. You do not need to do anything.'};
// V13: Remove manifold with rooms on it: what the Hub then no longer watches and how warm the boiler's water can be
// (manifold-refusals.json remove_manifold).
const REMOVE_MANIFOLD = {
 keep: 'The rooms stay set to floor heating.',
 limit: 'The Hub then no longer watches the highest water temperature of this manifold ({limit} °C).',
 limit_unknown: 'The Hub then no longer watches the highest water temperature of this manifold.',
 boiler: 'The water from the boiler can be up to {max} °C.',
 stay: 'If your floor cannot take that, keep the manifold.'};
// V17 (X5): a circuit with no room on it (manifold-refusals.json empty): a radiator group's first sentence, and what the pump of a
// circuit the Hub switches then does.
const EMPTY = {
 radiators: 'No room is on this radiator group any more.',
 pump: 'The pump does not run for warmth now. It still runs for a short time now and then.'};
// V14: another plug for a manifold that stays: what the Hub then does with the old plug, and that the pump goes to the new one
// (manifold-refusals.json plug_swap), in place of the full sentence of the plug.
const PLUG_SWAP = {
 off: 'If you save this, the Hub no longer switches the old plug. It goes off within half an hour. Connect the pump to the new plug afterwards.',
 on: 'If you save this, the Hub no longer switches the old plug. It goes on within half an hour and stays on. Connect the pump to the new plug afterwards.'};
// The room's save writes the manifolds after the room (decision 1): its refusal is "The room is saved, the floor heating is not."
// with the reason in the same words as here (settings_rooms._save_manifold_choice: mf_room__<key>).
const ROOM = 'The room is saved, the floor heating is not.';
// Ronde 4 (V12): one true sentence for the cases where "nothing was saved" or "not known" would contradict "the room is saved".
const ROOM_SAID = {
 e32_unreachable: 'The room is saved, the floor heating is not. The Hub could not be reached.',
 mf_no_answer_not_saved: 'The room is saved, the floor heating is not. The Hub did not answer. Try again.',
 mf_no_answer_unknown: 'The room is saved. Whether the floor heating is saved too is not known. Reload the page and check.',
 mf_save_unconfirmed: 'The room is saved. Whether the floor heating is saved too is not known. Reload the page and check.',
 mf_declined: ROOM};
// Ronde 8: a plan write the Hub refused for a manifold (plain mf_<code>) is said in the same words.
const roomError = code => (code.startsWith('mf_room__') ? ROOM_SAID[code.slice(9)] || ROOM + ' ' + (ERRORS[code.slice(9)] || ERRORS.mf_refused) : ERRORS[code] || null);
for (const en of Object.values(ERRORS)) TEXTS.nl[ROOM + ' ' + en] = TEXTS.nl[ROOM] + ' ' + (TEXTS.nl[en] || en);
// V14 (the director's decision of 17 December): an old circuit (before the room form) keeps its earlier answer until its form is saved
// (ManifoldForm.h saveForm: limitedBy becomes hubRegulates). What the Hub does now is said at the top of the manifold (manifold-refusals.json
// old_answer): never answered (the source's notChosen, no bound: the house's highest), "the manifold limits the water itself" (at most
// 50 °C); "nothing" says nothing. As the Hub's page (floor-manifold.js oldAnswer), when the number is known; V17 (5): also while its
// valve, probe or plug is missing (the line of the parts then says what to choose, and the Hub refuses the save in those words).
const OLD_ANSWER = {
 none: 'The Hub does not watch the highest water temperature of this manifold yet. The boiler\'s water can be up to {max} °C. The number below at \'Highest temperature in the manifold\' only counts once you tap Save. Choose what your floor can take.',
 manifold: 'The Hub now asks the boiler for water up to {max} °C for this floor. The number below at \'Highest temperature in the manifold\' only counts once you tap Save.'};
const oldAnswer = m => {
 const it = m?.live?.manifold;
 return it && Object.hasOwn(OLD_ANSWER, String(it.earlier)) ? it.earlier : null;
};
// The old answer's notice: [code, the number], or null (no old answer, or the house's highest not known).
const oldNotice = m => {
 const old = oldAnswer(m), top = m?.live?.plan_max, max = old === 'manifold' ? Math.min(known(top) ? top : 80, 50) : top;
 return old && known(max) ? [old, max] : null;
};

const NEW = 'new';
// V14: a sentence a choice makes appear comes into view whole, above the bar "You have changed something" (the bar's height as its
// scroll-margin), without moving the focus from the choice (the same as the room's line, emthera-settings-rooms.js intoView).
const intoView = el => requestAnimationFrame(() => requestAnimationFrame(() => {
 if (!el?.isConnected) return;
 const bar = el.getRootNode().querySelector?.('.savebar:not([data-state="idle"])');
 el.style.scrollMarginBottom = (bar ? bar.offsetHeight + 24 : 16) + 'px';
 el.scrollIntoView({block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
}));
const routeOf = id => '#heating/manifold' + (id ? '/' + encodeURIComponent(id) : '');
const known = v => typeof v === 'number' && Number.isFinite(v);
// The Hub's name of a manifold: its own, else "Manifold" / "Manifold 2" by its place among the floor circuits (floor.js nameOf).
const nameOf = (t, m, i) => (typeof m?.name === 'string' && m.name.trim() ? m.name : i > 0 ? t('Manifold {n}', {n: i + 1}) : t('Manifold'));
// Ronde 8 (Z5): a circuit in a sentence: its name between quotes, without the word before it when the name starts with it (the
// Hub's own "Verdeler 2"); a radiator group without a name is "the radiator group". A sentence that starts with it gets a capital.
const up = s => s.charAt(0).toUpperCase() + s.slice(1);
const whatOf = (t, m, i) => {
 if (m.kind === 'radiators') return m.name ? t(WHAT.radiators, {name: m.name}) : t(WHAT.radiators_unnamed);
 const name = nameOf(t, m, m.index ?? i);
 return t(/^(verdeler|manifold)(\s|$)/i.test(name) ? WHAT.manifold_own : WHAT.manifold, {name});
};
// Z4: for a circuit whose plug the Hub switched, in one sentence what the pump of this manifold or of these radiators does (the slot,
// V2; V13: no sentence of the parts); what to do with the plug is said after the removal (gone).
const freed = (t, m) => (m.plug === 'off' || m.plug === 'on' ? t(PLUG_BEFORE[(m.kind === 'radiators' ? 'radiators_' : '') + m.plug]) : '');
// The slot (V2, V8): the message after a removal, one paragraph per circuit: it is removed, and the full sentence of its plug (a
// radiator group's own).
const gone = (t, m, i) => {
 const plug = m.plug === 'off' || m.plug === 'on' ? (m.kind === 'radiators' ? RADIATOR_PLUG : PLUG)[m.plug] : null;
 return [up(t(WOULD_GO.removed, {what: whatOf(t, m, i)})), plug ? t(plug) : ''].filter(Boolean).join(' ');
};
// The sentence before the last room leaves a manifold (W3: the question "Remove room?"), the Hub's words put together; V16 (7): above
// Save (Z2) "If you save this, ... is removed too, because this is the last room on it.", then the pump.
const lastRoom = (t, c, i) => [up(t(WOULD_GO.last_room, {what: whatOf(t, c, i)})), freed(t, c)].filter(Boolean).join(' ');
const lastRoomSave = (t, c, i) => [up(t(WOULD_GO.last_room_save, {what: whatOf(t, c, i)})), freed(t, c)].filter(Boolean).join(' ');
// S2: the one question from the Hub's refusal (manifold_would_go): each circuit with all its rooms that go, in the form of "Remove
// manifold"; "No" saves nothing (``no``: in the second step of a room its stored part is said). V16 (1, 2): one circuit: "Remove X?",
// its rooms leave it ("leaves", more rooms "leave"), its pump; more: one title ("Remove X and Y?"; a third joins the first with a
// comma), per circuit a paragraph that starts with its rooms and names it, and "Yes, remove both".
function wouldGo(doc, code, t) {
 const list = (doc?.manifolds || []).filter(m => m && m.id);
 if (!list.length) return null;
 const rooms = names => names.map(n => "'" + n + "'").reduce((a, b, i, all) => (!i ? b : i === all.length - 1 ? t('{a} and {b}', {a, b}) : a + ', ' + b), '');
 const many = m => (m.rooms || []).length > 1, what = m => whatOf(t, m, 0), radiators = m => m.kind === 'radiators';
 const one = list.length === 1, m0 = list[0];
 const title = one ? up(t(WOULD_GO.question, {what: what(m0)}))
  : up(t(WOULD_GO.two_question, {what: list.slice(0, -1).map(what).join(', '), what2: what(list[list.length - 1])}));
 const why = m => [one ? t(radiators(m) ? (many(m) ? WOULD_GO.radiators_many : WOULD_GO.radiators) : many(m) ? WOULD_GO.manifold_many : WOULD_GO.manifold, {rooms: rooms(m.rooms || [])})
  : t(many(m) ? WOULD_GO.two_room_many : WOULD_GO.two_room, {rooms: rooms(m.rooms || []), what: what(m)}), freed(t, m)].filter(Boolean).join(' ');
 return {title, text: list.map(why), confirm: t(one ? 'Yes, remove it' : WOULD_GO.two_yes), cancel: t(one ? 'No, keep it' : WOULD_GO.two_no),
  danger: true, no: code.startsWith('mf_room__') ? 'mf_room__mf_declined' : 'mf_declined', done: list.map(m => gone(t, m, 0))};
}
// The one request (floor.js request): every manifold the Hub shows with its rooms AS THE HUB'S ANSWER GAVE THEM (one left out is
// removed), changed only by this screen's choice, and the version read (ronde 4, V10: never filtered with a reading of the plan). Without
// the Hub's answer read there is no request (null): the backend writes nothing and says so.
function request(live, edit) {
 if (!live || !live.version || !Array.isArray(live.manifolds)) return null;
 const entries = live.manifolds.map(m => ({id: m.id, rooms: (m.rooms || []).slice()}));
 if (edit) edit(entries);
 return {version: live.version, manifolds: entries};
}

/* ---- the parts' names and what they report now (floor-manifold.js valveParts, probeParts, plugParts, valveNow, probeNow, plugNow) ---- */
const deviceName = (t, d, word) => d?.label || d?.display || t(word);
function parts(t, live, it) {
 const offer = it || live.new || {}, dev = live.devices || {gateways: {}, pills: {}, plugs: {}};
 const valves = (offer.valves || []).map(key => {
  const [, n, id] = /^g(\d+):(\d+)$/.exec(key) || [];
  return {key, title: dev.gateways[n]?.valves?.[id] || t('Valve {n}', {n: id})};
 });
 const names = Object.fromEntries((live.manifolds || []).map((m, i) => [m.id, nameOf(t, m, i)]));
 const probes = (offer.probes || []).map(p => {
  const [n, c] = String(p.key).split(':').map(Number);
  const busy = p.busy === 'manifold' ? t(BUSY.manifold, {name: names[p.manifold] || p.manifold}) : p.busy === 'loop' ? t(BUSY.loop, {n: p.loop})
   : p.busy ? t(BUSY[p.busy] || BUSY.boiler) : '';
  return {key: p.key, busy, title: deviceName(t, dev.pills[n], 'The Pill') + ' · ' + t('probe {n}', {n: (c - 100) % 100 + 1})};
 });
 const plugs = (offer.plugs || []).map(n => ({key: String(n), title: deviceName(t, dev.plugs[n], 'Plug')}));
 return {valves, probes, plugs};
}
// [tone, words, reports]; quiet: a manifold not in use shows nothing red.
function partNow(ctx, part, key, quiet) {
 const {t, kit, hass} = ctx, now = ctx.model.live?.now || {}, bad = quiet ? 'attention' : 'error';
 const since = s => (known(s) ? kit.time.moment(hass, Date.now() - s * 1000) : '—');
 if (!key || !ctx.model.live?.status_read) return ['rest', '', false];
 if (part === 'valve') {
  const [, n] = /^g(\d+):/.exec(key) || [], gw = now.devices?.[n], v = now.valves?.[key];
  if (gw && gw.health !== 'ok' && gw.health !== 'waiting') return [bad, t('The BLU Gateway does not answer.'), false];
  if (!v || v.health === 'waiting') return ['rest', t('Waiting for a report'), false];
  if (v.health === 'ok') return ['ok', t('Reports') + (known(v.pos) ? ' · open ' + v.pos + ' %' : ''), true];   // "open {pct} %": the same in both languages
  if (v.health === 'silent' || v.health === 'offline') return [bad, t('Silent since {time}', {time: since(v.age_s)}), false];
  return [bad, t(v.health === 'unpaired' ? 'Not paired with the gateway' : 'Not found at the gateway'), false];
 }
 if (part === 'probe') {
  const [n] = String(key).split(':'), pill = now.devices?.[n], p = now.probes?.[key];
  if (pill && pill.health !== 'ok' && pill.health !== 'waiting') return [bad, t('The Pill does not answer. Does it have power?'), false];
  if (!p || p.health === 'waiting' || p.health === 'none') return ['rest', t('Waiting for a reading'), false];
  if (p.health === 'ok') return ['ok', t('Measures {t} now', {t: kit.degrees(p.t_c, '°C', hass)}), true];
  return [bad, t(p.health === 'missing' ? 'Not found on The Pill' : 'No reading'), false];
 }
 const s = now.plugs?.[key];
 if (!s || s.health === 'waiting') return ['rest', t('Waiting for the first answer'), false];
 if (s.health === 'ok') return ['ok', t('Connected') + (typeof s.output === 'boolean' ? ' · ' + t(s.output ? 'pump on' : 'pump off') : ''), typeof s.output === 'boolean'];
 if (s.health === 'unreachable') return [bad, t('Not reachable since {time}', {time: since(s.unreachable_since_s)}), false];
 return [bad, t(s.health === 'wrong_device' ? 'Another device answers at its address' : s.health === 'auth_failed' ? 'The password is not accepted' : 'The plug reports an error'), false];
}

/* ---- the list (#heating/manifold) ---- */
function manifoldList(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit, live = m.live || {};
 const rows = (live.manifolds || []).map((it, i) => ctx.row({label: nameOf(t, it, i), icon: 'floor', route: routeOf(it.id), data: {manifold: it.id},
  summary: [[t(it.in_use ? 'In use' : 'Not yet mounted'), Object.values(it.room_names || {}).join(', ')].filter(Boolean).join(' · ')]}));
 const add = live.add || {}, why = !add.may && add.why && add.why !== 'no_free_room' ? (add.radiator_group && add.why === 'no_slot' ? ADD.no_slot_radiator_group : ADD[add.why]) : null;
 if (!why && !ctx.readOnly) rows.push(ctx.row({label: t('Add manifold'), icon: 'plus', route: routeOf(NEW), data: {manifold: NEW}}));
 const cards = [rows.length ? h('div', {class: 'card list ht-list', 'data-manifolds': ''}, ...rows) : null];
 if (why) cards.push(h('p', {class: 'help mf-why', 'data-add-why': add.why}, t(why)));
 cards.push(h('p', {class: 'help mf-parts', 'data-parts-hint': ''}, t('Is your valve, probe or plug not listed?') + ' ',
  h('a', {href: '#devices/shelly', on: {click: e => { e.preventDefault(); ctx.navigate('#devices/shelly'); }}, text: t('Open the Shelly devices')})));
 // Decision 7: a radiator group with its own pump is no manifold; it keeps its three fields of 1.4.12. V17: one the Hub may remove
 // (no room of the plan on it) says so, what its pump does (empty), and in place of a button that it can be removed on the Hub's page
 // (the button in Home Assistant, X5, is after 1.4.13).
 for (const r of m.radiators || []) {
  cards.push(ctx.radiatorCard(r, r.removable === true ? h('p', {class: 'help', 'data-radiators-empty': ''},
   [t(EMPTY.radiators), r.plug ? t(EMPTY.pump) : '', t('You can remove it on the Hub\'s page.')].filter(Boolean).join(' ')) : null));
 }
 return h('div', {class: 'ht-stack'}, ...cards);
}

/* ---- one manifold (#heating/manifold/<id>, #heating/manifold/new) ---- */
// A list of the Hub's parts: the ones that may be chosen, a busy probe listed with why and not to be picked (decision 5).
const pick = (ctx, list, none) => o => {
 const {h, shell} = ctx.kit, id = 'mf-' + o.key + '-' + Math.random().toString(36).slice(2, 8);
 const select = h('select', {id, class: 'input', 'data-fk': o.key, disabled: o.disabled});
 select.append(h('option', {value: '', text: ctx.t(none)}), ...list.map(p => h('option', {value: p.key, text: p.busy ? p.title + ' · ' + p.busy : p.title, disabled: !!p.busy})));
 if (o.value && !list.some(p => p.key === o.value)) select.append(h('option', {value: o.value, text: o.value}));
 select.value = o.value ?? '';
 const api = shell('select', {...o, id}, select);
 api.target = () => select;
 Object.defineProperty(api, 'value', {get: () => select.value, set: v => { select.value = v ?? ''; }});
 select.addEventListener('change', () => o.onChange?.(select.value));
 api.describe();
 return api;
};
// The rooms of a new manifold: the rooms with floor heating that no manifold has (the Hub's free_rooms).
const roomPicks = (ctx, free) => o => {
 const {h, shell} = ctx.kit, box = h('div', {class: 'choices mf-rooms'}), chosen = new Set(o.value || []);
 for (const r of free) {
  const id = 'mf-room-' + Math.random().toString(36).slice(2, 8), input = h('input', {type: 'checkbox', id, value: r.id, disabled: o.disabled, 'data-manifold-room': r.id});
  input.checked = chosen.has(r.id);
  input.addEventListener('change', () => { input.checked ? chosen.add(r.id) : chosen.delete(r.id); o.onChange?.(free.map(x => x.id).filter(x => chosen.has(x))); });
  box.append(h('label', {class: 'choice', for: id}, input, h('span', {class: 'choice-text'}, h('span', {class: 'choice-label', text: r.name}))));
 }
 if (!free.length) box.append(h('p', {class: 'help', text: ctx.t(ADD.no_free_room)}));
 const api = shell('rooms', {...o, id: 'mf-rooms'}, box, false);
 api.target = () => box.querySelector('input') || box;
 Object.defineProperty(api, 'value', {get: () => [...chosen], set: v => { chosen.clear(); for (const x of v || []) chosen.add(x); }});
 return api;
};
// The values of the form: the Hub's version and what the form shows (a name left empty keeps the stored one: the Hub's rule).
function formValues(m) {
 const live = m.live || {}, it = live.manifold;
 const v = {version: live.version || '', name: it?.name || '', valve: it?.valve || '', probe: it?.probe || '', plug: known(it?.plug) && it.plug ? String(it.plug) : '',
  max_c: known(it?.max_c) ? it.max_c : 50};
 if (!it) v.rooms = [];
 if (it?.learn_switch?.may || it?.learn) v.learn = it.learn === true;
 return v;
}
const FORM_KEYS = ['name', 'valve', 'probe', 'plug', 'max_c'];
// What a save of the form sends: the form only when a field of it changed (as the Hub's page), or while an old answer stands; the valve
// switch when it changed.
function formRequest(v, m, t) {
 const live = m.live || {}, it = live.manifold, shown = formValues(m);
 const floors = (live.manifolds || []).length;
 const name = String(v.name || '').trim() || (it ? '' : nameOf(t, null, floors));
 const form = {name, valve: v.valve || '', probe: v.probe || '', plug: v.plug ? Number(v.plug) : 0, max_c: known(v.max_c) ? v.max_c : 0};
 if (!it) {
  const sent = request(live, entries => entries.push({rooms: v.rooms || [], form}));
  // X7: each room of a new manifold comes from no manifold (the rooms the Hub said are free)
  return {request: sent && (v.rooms || []).length ? {...sent, from: Object.fromEntries(v.rooms.map(r => [r, null]))} : sent};
 }
 return {request: request(live, entries => {
  const e = entries.find(x => x.id === it.id);
  // V14: while an old answer stands, a save without a change sends the form as it stands (the Hub then drops the old answer)
  if (oldAnswer(m) || FORM_KEYS.some(k => String(v[k] ?? '') !== String(shown[k] ?? ''))) e.form = form;
  if ('learn' in v && v.learn !== shown.learn) e.learn = v.learn === true;
 })};
}
function manifoldForm(ctx) {
 const {kit, t, model: m, values: v} = ctx, {h} = kit, live = m.live || {}, it = live.manifold;
 const index = it ? (live.manifolds || []).findIndex(x => x.id === it.id) : (live.manifolds || []).length;
 const offer = parts(t, live, it), quiet = !it?.in_use, cards = [];
 // V14: the line under a part follows the choice: the stored part says what it reports; another part what the panel knows of it (the
 // Hub's status of every Shelly part); nothing known (waiting for a first report): no line, never the line of the part that was there.
 const stored = part => String((part === 'plug' ? it?.plug : it?.[part]) || ''), nows = {};
 const drawNow = part => {
  const key = v[part] ? String(v[part]) : '', [tone, words] = partNow(ctx, part, key, quiet);
  nows[part].replaceChildren(...(words && (key === stored(part) || tone !== 'rest') ? [kit.statusLine(words, tone)] : []));
 };
 const line = part => { nows[part] = h('div', {class: 'mf-now', 'data-now': part}); drawNow(part); return nows[part]; };
 // 0. V14: an old circuit's earlier answer: what the Hub asks of the boiler now, at the top.
 // V16: who cannot save (not an administrator) gets it without the sentences about saving: only those before "The number below"
 // (never answered: the first two; "the manifold limits the water itself": the first).
 const oldSaid = oldNotice(m);
 if (oldSaid) {
  const all = t(OLD_ANSWER[oldSaid[0]], {max: oldSaid[1]});
  const words = ctx.readOnly ? all.split(/(?<=\.)\s+/).slice(0, oldSaid[0] === 'none' ? 2 : 1).join(' ') : all;
  const notice = kit.notice(kit.together(words), 'warning');
  notice.dataset.oldAnswer = oldSaid[0];
  cards.push(notice);
 }
 // 1. The state, and "Everything is mounted: switch on" when the Hub says it may (else the line why). V17 (5): the line of the parts
 // follows the choice, as the Hub's page (floor-manifold.js paint): one not chosen says what to choose (the Hub's manifold_needs_parts).
 let drawAll = () => {};
 if (it) {
  const all = h('div', {class: 'mf-now', 'data-all': ''});
  drawAll = () => {
   const keys = ['valve', 'probe', 'plug'].map(part => (v[part] ? String(v[part]) : '')), chosen = keys.every(Boolean);
   const reports = chosen && ['valve', 'probe', 'plug'].every((part, i) => partNow(ctx, part, keys[i], quiet)[2]);
   all.replaceChildren(kit.statusLine(t(!chosen ? ERRORS.mf_manifold_needs_parts : reports ? 'All parts answer.' : 'Not every part answers yet.'), reports ? 'ok' : 'attention'));
  };
  drawAll();
  const state = [all, kit.statusLine(t(it.in_use ? 'In use.' : 'Not yet mounted.'), it.in_use ? 'ok' : 'rest')];
  if (!it.in_use) {
   const sw = it.switch_on || {};
   if (sw.may && !ctx.readOnly) state.push(kit.button(t('Everything is mounted: switch on'), () => ctx.act({request: request(live, es => { es.find(x => x.id === it.id).switch_on = true; })}),
    'filled', {'data-switch-on': ''}));
   else if (sw.why && sw.why !== 'in_use') {
    const why = {valve_not_reporting: ['valve', it.valve], probe_not_reporting: ['probe', it.probe], plug_not_reporting: ['plug', it.plug ? String(it.plug) : '']}[sw.why];
    state.push(h('p', {class: 'help', 'data-why': sw.why}, t(SWITCH_ON[sw.why] || '', {why: why ? partNow(ctx, why[0], why[1], quiet)[1] : ''})));
   }
  }
  cards.push(kit.card({cls: 'form mf-state', data: {'manifold-state': it.id}}, ...state));
 }
 // 2. The form: the name, (a new one: its rooms), the valve, the probe, the plug, the highest temperature.
 const notes = h('div', {class: 'mf-notes', 'data-on-save': '', hidden: true});
 // What a save brings (the Hub's on_save), said before it: shown once something is changed. V14: another plug chosen for a manifold that
 // stays says what the Hub then does with the old plug and that the pump goes to the new one (plug_swap), in place of the full sentence
 // of the plug, as the Hub's page does (floor-manifold.js swapped); it follows the choice. V17 (2): at every manifold whose plug the Hub
 // switches, also an ordinary one in use (no on_save.plug).
 const save = it?.on_save || {}, plugNote = h('div', {class: 'mf-notes', 'data-plug-note': ''});
 const swappable = !!it?.switched && Number.isInteger(it.plug) && it.plug > 0;
 const drawPlug = changed => {
  const swapped = swappable && v.plug != null && v.plug !== '' && String(v.plug) !== String(it.plug);
  const words = swapped ? t(PLUG_SWAP[it.rest_off ? 'off' : 'on']) : save.plug ? t(PLUG[save.plug] || '') : '';
  plugNote.replaceChildren(...(words ? [kit.notice(words, 'warning')] : []));
  if (changed && words) intoView(plugNote.firstChild);
 };
 drawPlug();
 const touched = key => { notes.hidden = false; if (key in nows) { drawNow(key); drawAll(); } if (key === 'plug') drawPlug(true); };
 const field = (kind, key, o) => ctx.field(kind, key, {...o, onChange: () => touched(key)});
 const fields = [field('text', 'name', {label: t('Name of the manifold'), maxlength: 32, placeholder: nameOf(t, it, index)})];
 if (!it) fields.push(field(roomPicks(ctx, live.free_rooms || []), 'rooms', {label: t('Rooms on this manifold')}));
 fields.push(field(pick(ctx, offer.valves, 'Choose a valve'), 'valve', {label: t('Valve on the manifold')}), line('valve'),
  field(pick(ctx, offer.probes, 'Choose a probe'), 'probe', {label: t('Probe in the manifold')}), line('probe'),
  field(pick(ctx, offer.plugs, 'Choose a plug'), 'plug', {label: t('Plug of the pump')}), line('plug'),
  h('p', {class: 'help mf-parts', 'data-parts-hint': ''}, t('Is your valve, probe or plug not listed?') + ' ',
   h('a', {href: '#devices/shelly', on: {click: e => { e.preventDefault(); ctx.navigate('#devices/shelly'); }}, text: t('Open the Shelly devices')})),
  field('stepper', 'max_c', {label: t('Highest temperature in the manifold'), unit: '°C', step: 1, min: 30, max: 50, help: kit.together(t('30 to 50 °C.')),
   more: [t('A maximum thermostat at the pump remains advisable.'), it?.switched && !it?.rest_off ? t('If the Hub drops out, the plug switches the pump back on by itself within half an hour.')
    : t('If the Hub drops out, the pump goes off within half an hour and the floor stays cold until the Hub is back.')].join(' ')}));
 if (known(it?.max_c) && it.max_c > 50) fields.push(h('p', {class: 'help', 'data-above': ''}, t('Stored is {n} °C. A manifold now takes at most 50 °C: choose 50 or lower to save.', {n: it.max_c})));
 const said = (save.drops || []).map(k => t(DROPS[k] || '', {n: save.min_supply_c})).filter(Boolean);
 notes.append(plugNote, ...said.map(text => kit.notice(text, 'warning')));
 cards.push(kit.card({cls: 'form', data: {'manifold-form': it?.id || NEW}}, h('div', {class: 'fields'}, ...fields.filter(Boolean)), save.plug || said.length || swappable ? notes : null));
 // 3. The Hub learns the valve: only when the Hub says it may (in use, with its valve, its probe and a pump the Hub switches).
 if (it && 'learn' in v && it.learn_switch?.may) cards.push(kit.card({cls: 'form', data: {learn: it.id}}, ctx.learnBlock({id: it.id, key: 'learn', lines: live.learn_lines || [], fold: true})));
 // 4. Its rooms (each a link to the room); a manifold is removed when its last room leaves it.
 if (it) {
  const names = Object.entries(it.room_names || {});
  cards.push(kit.card({title: t('Rooms on this manifold'), cls: 'form', data: {'manifold-rooms': it.id}},
   names.length ? h('ul', {class: 'mf-list'}, ...names.map(([id, name]) => h('li', {}, h('a', {href: '#rooms/' + encodeURIComponent(id), 'data-room-link': id,
    on: {click: e => { e.preventDefault(); ctx.navigate('#rooms/' + encodeURIComponent(id)); }}, text: name}))))
    : h('p', {class: 'help', text: t('No room is on this manifold yet. Choose it at the room.')}),
   // V17: no room on it: what its pump does when the Hub switches it (empty.pump), as the Hub's page
   !names.length && it.switched ? h('p', {class: 'help', 'data-manifold-no-rooms-pump': '', text: t(EMPTY.pump)}) : null,
   names.length ? h('p', {class: 'help', text: t('The manifold is removed when the last room leaves it.')}) : null));
  // 5. Remove manifold, with the Hub's question first; after the removal the list says what its plug does now (the slot, V2).
  if (!ctx.readOnly) {
   // Z5 (ronde 8): its name between quotes. The slot: the question is the window's title (as the Hub's question of S2), the rest
   // below it. V13: with rooms on it, what the Hub then no longer watches (this manifold's highest temperature) and how warm the
   // boiler's water can then be (the house's highest), as the Hub's page says it (floor-manifold.js): only "the rooms keep their
   // floor heating" when the house's highest is not above this manifold's, or when the Hub does not watch it now (in use, its limit
   // never answered: the source's notChosen, no bound); a number that is not known is left out. Then what its pump does. V14: under
   // the old answer "the manifold limits the water itself" the Hub watches 50 °C (LearnBounds.h circuitCapC, limitsItself), not the
   // number on the form: the sentence without the number.
   const what = whatOf(t, it, index), plug = it.on_remove?.plug;
   const watched = it.in_use === false || it.earlier !== 'none', top = live.plan_max, limit = it.earlier === 'manifold' ? null : it.max_c;
   const small = known(top) && known(limit) && top <= limit;   // as the Hub's page: under 'limits itself' no number to compare with
   // V16 (6): first the rooms and the pump, then in a paragraph of its own what the Hub then no longer watches.
   const watch = !names.length || !watched || small ? ''
    : [known(limit) ? t(REMOVE_MANIFOLD.limit, {limit}) : t(REMOVE_MANIFOLD.limit_unknown),
     known(top) ? t(REMOVE_MANIFOLD.boiler, {max: top}) : '', t(REMOVE_MANIFOLD.stay)].filter(Boolean).join(' ');
   const text = [[names.length ? t(REMOVE_MANIFOLD.keep) : '', freed(t, {plug})].filter(Boolean).join(' '), watch].filter(Boolean);
   // S1, X3: the question says the removal itself, so the request names the manifold (gone)
   const sent = request(live, es => { es.splice(es.findIndex(x => x.id === it.id), 1); });
   cards.push(h('div', {class: 'mf-remove'}, kit.button(t('Remove manifold'), () => ctx.act({request: sent && {...sent, gone: [it.id]}},
    {title: up(t('Remove {what}?', {what})), text, confirm: t('Yes, remove it'), cancel: t('No, keep it'), danger: true,
     done: [gone(t, {name: it.name, plug}, index)]}), 'danger', {'data-remove': ''})));
  }
 }
 return h('div', {class: 'ht-stack mf-form'}, ...cards);
}

const CSS = `.mf-form .ot-status{margin:0}.mf-now{display:contents}.mf-state{display:grid;gap:var(--ot-s2)}.mf-state .btn{justify-self:start}
.mf-notes{display:grid;gap:var(--ot-s2);margin-top:var(--ot-s3)}.mf-notes[hidden]{display:none}.mf-list{margin:0;padding-left:20px;display:grid;gap:0}
.mf-list a,.mf-parts a{color:var(--ot-link);min-height:44px;display:inline-flex;align-items:center}.mf-remove{display:flex;margin-top:var(--ot-s2)}
.mf-rooms{display:grid;gap:var(--ot-s1)}.mf-why{margin:0}
/* read on a phone (the owner's rule): the manifolds' labels, choices and lines 16 px, their explanations 14 px, every tap 44 px */
.ot-heating[data-screen^="manifold"] :is(.label,.row-label,.choice-label,.ot-card-title,select.input,input.input,.ot-status){font-size:16px}
.ot-heating[data-screen^="manifold"] :is(.help,.row-line,.ot-more-text,.notice p){font-size:14px}
.ot-heating[data-screen^="manifold"] :is(select.input,input.input){min-height:44px}.mf-rooms .choice{min-height:44px;align-items:center}`;

// Hand this part to its section (emthera-settings-heating.js), which registers once every part of it is here.
(window.OpenThermostatSettingsParts ||= {})["heating_manifold"] = {manifoldList, manifoldForm, formValues, formRequest, oldNotice, roomError, css: CSS, texts: TEXTS, errors: ERRORS,
 words: {SWITCH_ON, LEARN_SWITCH, ADD, BUSY, DROPS, PLUG}, nameOf, request, wouldGo, lastRoom, lastRoomSave, gone, what: whatOf};
window.dispatchEvent(new CustomEvent('openthermostat-settings-part', {detail: "heating_manifold"}));
