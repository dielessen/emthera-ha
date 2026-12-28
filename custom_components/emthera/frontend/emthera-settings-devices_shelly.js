/* Devices, part Shelly devices (1.4.5 HA-PANEL-145: split from emthera-settings-devices.js, the module budget):
   the screens #devices/shelly and #devices/shelly/<id> (a device's health, The Pill's probes, a BLU Gateway's valves and
   the pump by hand), and the screen #devices/zigbee (1.4.14, only on a Hub with Zigbee), with their texts. Loaded by the panel with the other section modules (settings.SECTION_MODULES);
   it hands its screens to its section through window.OpenThermostatSettingsParts, and the section registers once it
   is here. */
const TEXTS = {
 nl: {
  'Saving…': 'Opslaan…',
  'Open the Hub': 'Open de Hub',
  '{n} paired': '{n} gekoppeld',
  'battery {value}': 'batterij {value}',
  'Zigbee devices': 'Zigbee-apparaten',
  'No Zigbee devices yet.': 'Nog geen Zigbee-apparaten.',
  'Zigbee is off.': 'Zigbee staat uit.',
  'Zigbee is starting.': 'Zigbee start.',
  'Zigbee does not work.': 'Zigbee werkt niet.',
  'You pair on the Hub\'s own page.': 'Koppelen doe je op de pagina van de Hub.',
  'Open it with the button below, then choose Settings, then Devices.': 'Open die met de knop hieronder en kies daar Instellingen, dan Apparaten.',
  'Bluetooth and the boiler carry on as usual.': 'Bluetooth en de ketel gaan gewoon door.',
  'Restart the Hub.': 'Herstart de Hub.',
  'The radio chip of this Hub needs new software first.': 'De radiochip van deze Hub heeft eerst nieuwe software nodig.',
  'The Hub cannot read its list of Zigbee devices. It removes nothing.': 'De Hub kan zijn lijst met Zigbee-apparaten niet lezen. Hij verwijdert niets.',
  'The Hub lost the pairing with your Zigbee devices. Pair them again on the Hub. Their rooms stay.': 'De Hub is de koppeling met je Zigbee-apparaten kwijt. Koppel ze opnieuw op de Hub. Hun ruimte blijft bewaard.',
  'A room with only a Zigbee thermometer asks for no heat after half an hour.': 'Een ruimte met alleen een Zigbee-thermometer vraagt na een half uur geen warmte meer.',
  'Your Zigbee valves keep the last temperature they got.': 'Je Zigbee-kranen houden de laatste temperatuur die ze kregen.',
  'Pair them again on the Hub.': 'Koppel ze opnieuw op de Hub.',
  'No room yet': 'Nog geen ruimte',
  'Being removed': 'Wordt verwijderd',
  'This valve regulates with its own temperature sensor.': 'Deze kraan regelt met zijn eigen temperatuursensor.',
  'This device has no room yet, so it does nothing.': 'Dit apparaat heeft nog geen ruimte en doet dus niets.',
  'You choose the room of this valve on the Hub.': 'De ruimte van deze kraan kies je op de Hub.',
  'Choose this thermometer in a room, under Temperature sources.': 'Kies deze thermometer in een ruimte, bij Temperatuurbronnen.',
  'The Hub cannot reach this device any more. Pair it again.': 'De Hub bereikt dit apparaat niet meer. Koppel het opnieuw.',
  'The Hub does not know yet how this device is doing. Wait a moment.': 'De Hub weet nog niet hoe het met dit apparaat gaat. Wacht even.',
  'The Hub has not heard this valve for a while. Check its battery and its distance.': 'De Hub hoorde deze kraan al een tijd niet. Controleer de batterij en de afstand.',
  'The Hub has not heard this thermometer for a while. Check its battery and its distance.': 'De Hub hoorde deze thermometer al een tijd niet. Controleer de batterij en de afstand.',
  'The valve did not answer twice in a row. Check its battery and its distance.': 'De kraan gaf twee keer achter elkaar geen antwoord. Controleer de batterij en de afstand.',
  'After a restart of the radio chip a valve can stay away for over an hour.': 'Na een herstart van de radiochip kan een kraan ruim een uur wegblijven.',
  'This valve is off and does not take what the Hub sets. Switch it on again at the valve itself.': 'Deze kraan staat op uit en neemt de stand van de Hub niet over. Zet hem op de kraan zelf weer aan.',
  'We have not tested this device ourselves. It may work.': 'Wij hebben dit apparaat niet zelf getest. Het kan werken.',
  'Last heard {n} s ago': '{n} s geleden gehoord',
  'Last heard {n} min ago': '{n} min geleden gehoord',
  'Last heard {n} h ago': '{n} uur geleden gehoord',
  'Shelly devices': 'Shelly-apparaten',
  '1 valve': '1 kraan',
  '{n} valves': '{n} kranen',
  'No reading': 'Geen meting',
  'Shelly device': 'Shelly-apparaat',
  'Add a Shelly device': 'Shelly-apparaat toevoegen',
  'No Shelly devices yet.': 'Nog geen Shelly-apparaten.',
  'IP address': 'IP-adres',
  'Remove device': 'Apparaat verwijderen',
  'Remove {name}?': '{name} verwijderen?',
  'The Hub stops reading and switching the device. The valves of a BLU Gateway stay in their rooms until you remove them under Rooms.': 'De Hub leest en schakelt het apparaat niet meer. De kranen van een BLU Gateway blijven in hun ruimtes tot je ze onder Ruimtes verwijdert.',
  'Probe roles': 'Sonderollen',
  'Choose the place of each probe.': 'Kies de plek van elke sonde.',
  'To keep the water at the manifold below its limit, a probe must sit on the manifold. A probe on the supply only measures.': 'Om het water op de verdeler onder de grens te houden, moet een sonde op de verdeler zitten. Een sonde op de aanvoer meet alleen.',
  'Probe {n}': 'Sonde {n}',
  'Back from floor loop {n}': 'Terug van vloergroep {n}',
  'Other probe {n}': 'Andere sonde {n}',
  'In manifold {name}': 'In verdeler {name}',
  'Valve of manifold {name}': 'Kraan van verdeler {name}',
  'Switches the pump of manifold {name}.': 'Schakelt de pomp van verdeler {name}.',
  'The Hub does not switch the pump of manifold {name}. It only reads the plug.': 'De Hub schakelt de pomp van verdeler {name} niet. Hij leest de plug alleen uit.',
  'Not yet mounted: the Hub does not switch this plug. Try it with the button on the plug itself.': 'Nog niet gemonteerd: de Hub schakelt deze plug niet. Probeer hem met de knop op de plug zelf.',
  'Plug of the pump: the Hub only reads it': 'Plug van de pomp: de Hub leest hem alleen uit',
  'Automatic: the Hub switches the plug.': 'Automatisch: de Hub schakelt de plug.',
  'Automatic: the Hub cannot switch the plug now.': 'Automatisch: de Hub kan de plug nu niet schakelen.',
  'Automatic.': 'Automatisch.',
  'The Hub does not switch the plug. It only reads it.': 'De Hub schakelt de plug niet. Hij leest hem alleen uit.',
  'Automatic: the Hub switches the plug only while it controls the boiler.': 'Automatisch: de Hub schakelt de plug alleen als hij de ketel regelt.',
  'Pump of manifold {name}.': 'Pomp van verdeler {name}.',
  'Switches the pump of a radiator group that was set up earlier.': 'Schakelt de pomp van een radiatorgroep die eerder is ingesteld.',
  'Switches the pump of manifold {name}. If the Hub drops out, the plug switches the pump off within half an hour.': 'Schakelt de pomp van verdeler {name}. Valt de Hub weg, dan zet de plug de pomp binnen een half uur uit.',
  'On by hand: {left} to go, then automatic again.': 'Met de hand aan: nog {left}, daarna weer automatisch.',
  'Off by hand: {left} to go, then automatic again.': 'Met de hand uit: nog {left}, daarna weer automatisch.',
  '{h} h {m} min': '{h} uur {m} min',
  'Pump of a radiator group that was set up earlier.': 'Pomp van een radiatorgroep die eerder is ingesteld.',
  'The Hub does not switch this plug: no manifold or radiator group uses it.': 'De Hub schakelt deze plug niet: geen verdeler of radiatorgroep gebruikt hem.',
  'not yet mounted': 'nog niet gemonteerd',
  'Not used': 'Niet gebruikt',
  'A manifold or radiator group measures with this probe. Change it first{on_hub}.': 'Een verdeler of radiatorgroep meet met deze sonde. Pas die eerst aan{on_hub}.',
  'Home → Heating settings': 'Huis → Verwarming',
  ' (on the Hub: {place})': ' (op de Hub: {place})',
  'Save probe roles': 'Sonderollen opslaan',
  'Probe roles saved.': 'Sonderollen opgeslagen.',
  'The Pill reports no probes yet.': 'The Pill meldt nog geen sondes.',
  'Try again': 'Opnieuw proberen',
  'Valves': 'Kranen',
  'Valve {id}': 'Kraan {id}',
  'room: {room}': 'ruimte: {room}',
  'No valves yet.': 'Nog geen kranen.',
  'Add valve': 'Kraan toevoegen',
  'Remove': 'Verwijderen',
  'Remove {valve}': '{valve} verwijderen',
  'The Hub stops reading and driving these valves. A valve in a room stays there until you remove it under Rooms → the room → Set up this room → Valves.': 'De Hub leest en stuurt deze kranen niet meer. Een kraan in een ruimte blijft daar tot je hem verwijdert onder Ruimtes → de ruimte → Ruimte instellen → Kranen.',
  'Look for valves at the gateway': 'Kranen zoeken bij de gateway',
  'Search again': 'Opnieuw zoeken',
  'Searching…': 'Zoeken…',
  'Tap a valve to add it.': 'Tik op een kraan om hem toe te voegen.',
  'Valves found so far can be added when the search is over.': 'Gevonden kranen kun je toevoegen als het zoeken klaar is.',
  'Already in the list': 'Staat al in de lijst',
  'Already in the list as “{name}”': 'Staat al in de lijst als “{name}”',
  'The gateway reports no paired valves. Pair them in the Shelly app first.': 'De gateway meldt geen gekoppelde kranen. Koppel ze eerst in de Shelly-app.',
  "Looking at the gateway's list of valves…": 'Kijken in de lijst met kranen van de gateway…',
  'Asking the gateway for each valve number (200 to 209)…': 'De gateway per kraannummer vragen, 200 tot en met 209…',
  'Reading the names of the valves…': 'De namen van de kranen lezen…',
  'Found {n} valve so far.': 'Tot nu toe {n} kraan gevonden.',
  'Found {n} valves so far.': 'Tot nu toe {n} kranen gevonden.',
  'Found {n} valve.': '{n} kraan gevonden.',
  'Found {n} valves.': '{n} kranen gevonden.',
  'Found {n} valve, but the search could not be finished:': '{n} kraan gevonden, maar het zoeken is niet helemaal gelukt:',
  'Found {n} valves, but the search could not be finished:': '{n} kranen gevonden, maar het zoeken is niet helemaal gelukt:',
  'No valves found:': 'Geen kranen gevonden:',
  "The gateway's list is too long for the Hub. The valve numbers 200 to 209 were asked one by one instead.": 'De lijst van de gateway is te lang voor de Hub. In plaats daarvan zijn de kraannummers 200 tot en met 209 een voor een gevraagd.',
  'This gateway cannot give a list of its valves (older software?). The numbers 200 to 209 were asked one by one instead.': 'Deze gateway kan geen lijst van zijn kranen geven (oudere software?). In plaats daarvan zijn de nummers 200 tot en met 209 een voor een gevraagd.',
  "The gateway's list could not be read. The numbers 200 to 209 were asked one by one instead.": 'De lijst van de gateway kon niet gelezen worden. In plaats daarvan zijn de nummers 200 tot en met 209 een voor een gevraagd.',
  'The gateway has more components than the Hub looks at. Valves far down its list may be missing.': 'De gateway heeft meer onderdelen dan de Hub bekijkt. Kranen ver onderaan de lijst kunnen ontbreken.',
  'The gateway did not answer (tried twice).': 'De gateway antwoordde niet (twee keer geprobeerd).',
  "Another device answers at the gateway's address. Check the address.": 'Op het adres van de gateway antwoordt een ander apparaat. Controleer het adres.',
  'The gateway wants a password that the Hub does not have or cannot use.': 'De gateway wil een wachtwoord dat de Hub niet heeft of niet kan gebruiken.',
  'The Hub was busy with the gateway. Try again.': 'De Hub was bezig met de gateway. Probeer het opnieuw.',
  'The search was interrupted because the settings were saved. Search again.': 'Het zoeken is onderbroken doordat de instellingen zijn opgeslagen. Zoek opnieuw.',
  "The gateway's answer for valve {n} could not be read.": 'Het antwoord van de gateway over kraan {n} kon niet gelezen worden.',
  'The Hub could not read the name of valve {n}. The valve is listed without a name. You can still add it.': 'De Hub kon de naam van kraan {n} niet lezen. De kraan staat zonder naam in de lijst. Je kunt hem toch toevoegen.',
  'The search did not work.': 'Het zoeken is niet gelukt.',
  "The gateway's list did not show these valves, but they answered when asked by number.": 'De lijst van de gateway toonde deze kranen niet. Toch antwoordden ze toen om het nummer werd gevraagd.',
  'The gateway has a valve with number {n} that the Hub cannot use. The Hub supports 200 to 299.': 'De gateway heeft een kraan met nummer {n} die de Hub niet kan gebruiken. De Hub kan 200 tot en met 299 aan.',
  'You can still add a valve by its number: use “Add valve”.': 'Je kunt een kraan ook met zijn nummer toevoegen: gebruik “Kraan toevoegen”.',
  'The search is taking longer than expected. Search again in a moment.': 'Het zoeken duurt langer dan verwacht. Zoek over een moment opnieuw.',
  'The gateway calls this valve “{name}”. Use this name?': 'De gateway noemt deze kraan “{name}”. Deze naam gebruiken?',
  'The device calls itself “{name}”. Use this name?': 'Het apparaat noemt zichzelf “{name}”. Deze naam gebruiken?',
  'Use this name': 'Deze naam gebruiken',
  'The name was longer than 32 bytes and was shortened.': 'De naam was langer dan 32 bytes en is ingekort.',
  'Some characters in the name are not allowed here and were replaced.': 'Sommige tekens in de naam zijn hier niet toegestaan en zijn vervangen.',
  'Cancel': 'Annuleren',
  'Name': 'Naam',
  'Rename': 'Hernoemen',
  'Rename {name}': '{name} hernoemen',
  'New name': 'Nieuwe naam',
  'Standard name': 'Standaardnaam',
  'Leave the field empty to use the standard name.': 'Laat het veld leeg voor de standaardnaam.',
  '{n} of 32 bytes': '{n} van 32 bytes',
  'Name saved.': 'Naam opgeslagen.',
  'A gateway takes at most 5 valves.': 'Een gateway neemt hoogstens 5 kranen.',
  'waiting for the first answer': 'wacht op het eerste antwoord',
  'connected': 'verbonden',
  'not reachable': 'niet bereikbaar',
  'another device answers at this address': 'op dit adres antwoordt een ander apparaat',
  'the password is not accepted': 'het wachtwoord wordt niet geaccepteerd',
  'the device reports an error': 'het apparaat meldt een fout',
  'waiting for a report': 'wacht op een melding',
  'reporting': 'meldt zich',
  'silent for 15 minutes': 'al 15 minuten stil',
  'not reporting': 'meldt zich niet',
  'not found at the gateway': 'niet gevonden bij de gateway',
  'not paired with the gateway': 'niet gekoppeld aan de gateway',
  'gateway not reachable': 'gateway niet bereikbaar',
  'On the manifold': 'Op de verdeler',
  'On the supply': 'Op de aanvoer',
  'On the return': 'Op de retour',
  'Waiting for a reading': 'Wacht op een meting',
  'Not found on The Pill': 'Niet gevonden op The Pill',
  'Brand': 'Merk',
  'Signal': 'Signaal',
  'Device id': 'Apparaat-id',
  'Instant updates': 'Directe meldingen',
  'Password': 'Wachtwoord',
  'Answers from': 'Antwoord van',
  'Restarts of the device': 'Herstarts van het apparaat',
  'Last problem': 'Laatste probleem',
  'Last report': 'Laatste melding',
  'Own control': 'Eigen regeling',
  'Battery saving': 'Batterij sparen',
  'Quiet mode': 'Stille stand',
  'Child lock': 'Kinderslot',
  'Reading correction': 'Meetcorrectie',
  'Stored': 'Opgeslagen',
  'None': 'Geen',
  'On': 'Aan',
  'Off': 'Uit',
  'good': 'goed',
  'fair': 'redelijk',
  'weak': 'zwak',
  '{n} s ago': '{n} s geleden',
  '{n} min ago': '{n} min geleden',
  '{n} h ago': '{n} uur geleden',
  'Off: the Hub asks the device regularly': 'Uit: de Hub vraagt het apparaat geregeld',
  'Being set up': 'Wordt ingesteld',
  'Not supported by this device: the Hub asks it regularly': 'Niet ondersteund door dit apparaat: de Hub vraagt het geregeld',
  'Could not be set up: the Hub asks the device regularly': 'Kon niet worden ingesteld: de Hub vraagt het apparaat geregeld'}};
const ERRORS = {
};

// What the section shares with this part (its screens' state and helpers) comes in once, when the section registers.
const build = ({ERRORS, SCREENS, JOBS, deviceName, valveName, standardName, sleep, icon, card, button, item, problem, state, routeTo, show, redraw, head, saved, flash, errorLine, POLL_GATEWAY_MS, GATEWAY_MS}) => {
const HEALTH = {waiting: 'waiting for the first answer', ok: 'connected', unreachable: 'not reachable', wrong_device: 'another device answers at this address',
 auth_failed: 'the password is not accepted', error: 'the device reports an error'};
const VALVE_HEALTH = {waiting: 'waiting for a report', ok: 'reporting', silent: 'silent for 15 minutes', offline: 'not reporting',
 missing: 'not found at the gateway', unpaired: 'not paired with the gateway', gateway: 'gateway not reachable'};
// The places of The Pill's probes (heating_link.PROBE_ROLES; the E32 page's three plain words: on the manifold, on the supply,
// on the return); loop_return_<n> and other_<n> are numbered.
const PIPES = {floor_supply: 'On the manifold', boiler_supply: 'On the supply', floor_return: 'On the return'};
const PROBE_HEALTH = {waiting: 'Waiting for a reading', no_reading: 'No reading', missing: 'Not found on The Pill'};
// The steps of a search and the Hub page's sentence for each (gateway_scan_result ``step``).
const STEPS = {list: 'Looking at the gateway\'s list of valves…', ids: 'Asking the gateway for each valve number (200 to 209)…', names: 'Reading the names of the valves…'};
// What went wrong in the list step (problems: step "list"), in the Hub page's words.
const LIST_WORDS = {too_large: 'The gateway\'s list is too long for the Hub. The valve numbers 200 to 209 were asked one by one instead.',
 rpc_error: 'This gateway cannot give a list of its valves (older software?). The numbers 200 to 209 were asked one by one instead.',
 malformed: 'The gateway\'s list could not be read. The numbers 200 to 209 were asked one by one instead.',
 cut: 'The gateway has more components than the Hub looks at. Valves far down its list may be missing.'};
// One plain sentence for one problem the search reports ({step, error, id?}); one for a code it does not know.
function problemWord(t, {step, error, id}) {
 if (/^(timeout|closed|connect_failed|http_error)$/.test(error)) return t('The gateway did not answer (tried twice).');
 if (error === 'wrong_device') return t('Another device answers at the gateway\'s address. Check the address.');
 if (/^(password_required|realm_mismatch|wrong_password|unsupported_auth)$/.test(error)) return t('The gateway wants a password that the Hub does not have or cannot use.');
 if (error === 'busy') return t('The Hub was busy with the gateway. Try again.');
 if (error === 'interrupted') return t('The search was interrupted because the settings were saved. Search again.');
 if (step === 'list' && LIST_WORDS[error]) return t(LIST_WORDS[error]);
 if (step === 'ids' && /^(too_large|malformed)$/.test(error)) return t('The gateway\'s answer for valve {n} could not be read.', {n: id});
 if (step === 'names') return t('The Hub could not read the name of valve {n}. The valve is listed without a name. You can still add it.', {n: id});
 return t('The search did not work.');
}
// The rule the Hub applies to a name, said before anything is sent: 32 BYTES (a letter with an accent is two), no control
// characters, a valve's name no quote or backslash. "" is fine: it means the standard name.
const bytes = text => new TextEncoder().encode(text).length;
const nameRefused = (text, valve) => bytes(text) > 32 || /[\u0000-\u001f\u007f]/.test(text) || (valve && /["\\]/.test(text));
const KIND_ICON = Object.freeze({switch: 'plug', probes: 'probe', gateway: 'gateway'});
const pipeOf = (role, t) => {
 if (PIPES[role]) return t(PIPES[role]);
 const m = /^(loop_return|other)_(\d+)$/.exec(role || '');
 return m ? t(m[1] === 'loop_return' ? 'Back from floor loop {n}' : 'Other probe {n}', {n: m[2]}) : role;
};
/* ---- "Details" (1.4.14): the rows of the Hub's page Devices, in its order and words; no row for what is not told ---- */
const HOOKS = {off: 'Off: the Hub asks the device regularly', pending: 'Being set up', registered: 'On',
 unsupported: 'Not supported by this device: the Hub asks it regularly', failed: 'Could not be set up: the Hub asks the device regularly'};
const signalText = (t, rssi) => (typeof rssi !== 'number' ? null
 : `${t(rssi >= -70 ? 'good' : rssi >= -85 ? 'fair' : 'weak')} (${rssi} dBm)`);
const agoText = (t, s) => (typeof s !== 'number' ? null : s < 60 ? t('{n} s ago', {n: Math.round(s)})
 : s < 5400 ? t('{n} min ago', {n: Math.round(s / 60)}) : t('{n} h ago', {n: Math.round(s / 3600)}));
const onOff = (t, v) => (typeof v === 'boolean' ? t(v ? 'On' : 'Off') : null);
const deviceRows = (t, f) => [
 ['Brand', f.brand], ['Type', f.type], ['Software', f.software], ['Device id', f.device_id],
 ['Instant updates', f.webhooks && (HOOKS[f.webhooks] ? t(HOOKS[f.webhooks]) : f.webhooks)],
 ['Password', typeof f.stored === 'boolean' ? t(f.stored ? 'Stored' : 'None') : null], ['Answers from', f.answers_from],
 ['Restarts of the device', typeof f.restarts === 'number' ? String(f.restarts) : null], ['Last problem', f.last_problem]
];
const valveRows = (t, f, lang) => [
 ['Brand', 'Shelly'], ['Type', 'BLU TRV'], ['Software', f.software], ['Signal', signalText(t, f.rssi)],
 ['Last report', agoText(t, f.age_s)], ['Own control', onOff(t, f.enable)], ['Battery saving', onOff(t, f.power_save)],
 ['Quiet mode', onOff(t, f.silent_mode)], ['Child lock', onOff(t, f.lock)],
 ['Reading correction', typeof f.offset_c === 'number' ? f.offset_c.toLocaleString(lang, {minimumFractionDigits: 1, maximumFractionDigits: 1}) + ' °C' : null]
];
// A sensor: brand and type follow from its profile. The line under its name says 'Shelly H&T', 'Xiaomi' or 'pvvx': what
// stands there is not said again.
const KINDS = {shelly_ht_display: [null, null], xiaomi_monitor_3: [null, 'Monitor 3'], shelly_blu_trv: ['Shelly', 'BLU TRV'], pvvx_thermometer: [null, 'Thermometer']};
const sensorRows = (t, f) => [
 ['Brand', KINDS[f.profile]?.[0]], ['Type', KINDS[f.profile]?.[1] && t(KINDS[f.profile][1])], ['Software', f.software], ['Signal', signalText(t, f.rssi)]
];
// The same word in Dutch: 'Details', 'Type', 'Software' and 'Thermometer' need no line in TEXTS.
const DETAILS_TITLE = 'Details';
const DETAILS_STYLE = `.dv-kv{margin:0;padding:var(--ot-s2) 0}.dv-kv>div{display:flex;flex-wrap:wrap;gap:0 var(--ot-s3);justify-content:space-between;padding:var(--ot-s1) 0}
.dv-kv dt{color:var(--ot-muted)}.dv-kv dd{margin:0;min-width:0;overflow-wrap:anywhere;text-align:right}.dv-more{margin:0 0 var(--ot-s2)}`;
// What the screen's opened lines read once, for as long as you stay on it.
const detailsOf = id => (state.details?.ask === 'details/' + id ? state.details
 : (state.details = {ask: 'details/' + id, open: new Set(), answer: null, loading: false, error: null}));
async function loadDetails(d) {
 const ctx = state.ctx;
 if (!ctx || d.answer || d.loading) return;
 d.loading = true; d.error = null;
 try {
  d.answer = (await ctx.hass.callWS({type: 'emthera/settings/get', entry_id: ctx.entry_id, section: 'devices', item: d.ask})).model.live;
 } catch (e) { d.error = ctx.errorText(e?.code); }
 d.loading = false;
 if (state.details === d) redraw();
}
function detailsFold(ctx, d, key, rows) {
 const {kit, t} = ctx, {h} = kit;
 const body = d.error ? kit.inlineError(d.error) : !d.answer ? kit.skeleton('rows', 2)
  : h('dl', {class: 'dv-kv'}, ...rows(d.answer).filter(([, v]) => v).map(([k, v]) => h('div', {}, h('dt', {text: t(k)}), h('dd', {text: v}))));
 return h('div', {class: 'dv-more', 'data-details': key}, h('style', {text: DETAILS_STYLE}), kit.fold({key: 'details-' + key, title: DETAILS_TITLE, open: d.open.has(key),
  onToggle: on => { if (on) { d.open.add(key); loadDetails(d); } else d.open.delete(key); }}, body));
}
const sensorDetails = (ctx, address) => detailsFold(ctx, detailsOf(address), 'sensor', a => sensorRows(ctx.t, a.facts));
/* ---- Shelly devices ---- */
function healthChip(t, health) {
 if (!HEALTH[health]) return null;
 const bad = !['ok', 'waiting'].includes(health);
 return [t(HEALTH[health]), problem(bad), bad ? 'alert' : health === 'ok' ? 'check' : null];
}
function shellyScreen(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit, sh = m.shelly, live = m.live?.shelly || {};
 const out = [head(ctx, t('Shelly devices'), t(SCREENS.shelly[1]))];
 out.push(flash(ctx, 'shelly') || saved(ctx, ['removed']));
 if (!sh) return [...out, kit.notice(t(ERRORS.shelly_unsupported), 'info')];
 const full = sh.devices.length >= sh.max_devices;
 const add = button(kit, t('Shelly device'), () => ctx.navigate('#devices/shelly-add'), 'filled', 'plus',
  {disabled: ctx.readOnly || full, 'aria-label': t('Add a Shelly device'), 'data-add-device': ''});
 if (!sh.devices.length) return [...out, h('div', {class: 'ot-card'}, kit.empty({icon: 'devices', text: t('No Shelly devices yet.'), action: add}))];
 out.push(kit.h('div', {class: 'dv-toolbar end'}, add));
 if (full) out.push(h('p', {class: 'help dv-full', text: t(ERRORS.shelly_full)}));
 const list = h('div', {class: 'card list', 'data-list': 'shelly'});
 for (const d of sh.devices) {
  const valves = d.kind === 'gateway' ? (d.valves || []).length : null;
  list.append(item(kit, {name: KIND_ICON[d.kind] || 'devices', label: deviceName(d, live, t), data: {device: d.id},
   lines: [[t(jobOf(d)), d.ip].join(' · '), valves == null ? '' : valves === 1 ? t('1 valve') : t('{n} valves', {n: valves})],
   chips: [healthChip(t, live[String(d.n)])], route: routeTo('device/' + d.id), onClick: () => show('device/' + d.id)}));
 }
 out.push(list);
 return out;
}
// F-2a (G5, S1): a circuit from before has no place on a Hub with the room form where it is changed: the sentence then names none.
const onHubOf = (t, o) => (o?.new_place ? '' : t(' (on the Hub: {place})', {place: t('Home → Heating settings')}));
// F-2a (G4): what a manifold keeps a plug, probe or valve for, in the Hub's words (the Hub's own sentences, shelly.js).
const mountedWord = (t, holder) => (holder.mounted ? '' : ' · ' + t('not yet mounted'));
const keptWords = {probe: (t, o) => t('In manifold {name}', {name: o.name}) + mountedWord(t, o),
 valve: (t, o) => t('Valve of manifold {name}', {name: o.name}) + mountedWord(t, o),
 plug: (t, o) => (o.mounted ? t(o.control === false ? 'The Hub does not switch the pump of manifold {name}. It only reads the plug.'
   : o.rest_off ? 'Switches the pump of manifold {name}. If the Hub drops out, the plug switches the pump off within half an hour.'
   : 'Switches the pump of manifold {name}.', {name: o.name})
  : t('Not yet mounted: the Hub does not switch this plug. Try it with the button on the plug itself.'))};
// 1.4.14 (A1): a plug's line says it is only read while the Hub does not switch it (model not_switched, floor_circuits.py).
const jobOf = d => (d.not_switched && !d.manual ? 'Plug of the pump: the Hub only reads it' : JOBS[d.kind]);
const NOT_SWITCHED = {off: 'The Hub does not switch the plug. It only reads it.',
 idle: 'Automatic: the Hub switches the plug only while it controls the boiler.',
 unused: 'The Hub does not switch this plug: no manifold or radiator group uses it.'};
// While the Hub may switch the plug (model switching): the Hub page's words; "Automatic." alone while its state is not known.
const SWITCHING = {on: 'Automatic: the Hub switches the plug.', unreachable: 'Automatic: the Hub cannot switch the plug now.', unread: 'Automatic.'};
// Switched by hand, on the Hub or from Home Assistant: the Hub page's sentence, with the time still to go when it was read.
const HAND = {on: 'On by hand: {left} to go, then automatic again.', off: 'Off by hand: {left} to go, then automatic again.'};
// "min" is the same in both languages; "uur" instead of the Hub page's "u", which in this panel would read as the formal you.
const span = (t, m) => (m < 90 ? `${Math.max(1, Math.round(m))} min` : t('{h} h {m} min', {h: Math.floor(m / 60), m: Math.round(m % 60)}));
// The lines about a plug's switching: the manifold's own (the Hub's words), "Switches ..." only where that is true, else the
// manifold by name; then why the Hub does not switch, or what it does now, or that it is switched by hand.
const plugLines = (t, d) => {
 const hand = d.manual, idle = d.not_switched === 'idle', unsure = ['unreachable', 'unread'].includes(d.switching);
 const own = d.holder && !d.old_group;
 // Not mounted, or only read: its own sentence, whatever the state.
 const named = own && d.holder.mounted && d.holder.control !== false && (idle || unsure);
 const mine = !own ? null : named ? t('Pump of manifold {name}.', {name: d.holder.name}) : keptWords.plug(t, {...d.holder, rest_off: d.rest_off});
 // A radiator group from before the manifolds: the same rule, in the Hub's words.
 const group = !d.old_group ? null : d.switching === 'on' ? t('Switches the pump of a radiator group that was set up earlier.')
  : d.not_switched === 'idle' || d.not_switched === 'off' || unsure ? t('Pump of a radiator group that was set up earlier.') : null;
 const why = NOT_SWITCHED[d.not_switched] && (idle ? !hand : !own && !hand) ? t(NOT_SWITCHED[d.not_switched]) : null;
 const now = hand ? t(HAND[hand.mode], {left: span(t, hand.left_s / 60)}) : SWITCHING[d.switching] ? t(SWITCHING[d.switching]) : null;
 return [mine && [{'data-holder': 'plug'}, mine], group && [{'data-group': ''}, group], why && [{'data-switching': ''}, why],
  now && [{'data-switching': ''}, now]].filter(Boolean);
};
function deviceScreen(ctx, id) {
 const {kit, t, model: m} = ctx, {h} = kit, d = m.device, live = m.live?.shelly || {};
 if (m.supported === false) return [head(ctx, t('Shelly device'), null), kit.notice(t(ERRORS.shelly_unsupported), 'info')];
 if (!d) {  // a link to a device that was removed
  return [head(ctx, t('Shelly device'), null), kit.notice(t('No Shelly devices yet.'), 'info',
   kit.button(t('Shelly devices'), () => show('shelly'), 'outlined', {'data-to-list': ''}))];
 }
 const out = [head(ctx, deviceName(d, live, t), t(jobOf(d)))];
 const chip = healthChip(t, live[String(d.n)]);
 out.push(h('div', {class: 'ot-card dv-facts'}, h('span', {class: 'row-icon'}, icon(kit, KIND_ICON[d.kind] || 'devices')),
  h('div', {class: 'dv-fact'}, h('span', {class: 'label', text: t('IP address')}), h('span', {class: 'dv-ip', text: d.ip})),
  chip ? kit.chip(...chip) : null));
 out.push(flash(ctx, 'rename'), nameCard(ctx, d, live));
 if (d.kind === 'probes') out.push(pillCard(ctx, d));
 if (d.kind === 'gateway') out.push(flash(ctx, 'valve') || saved(ctx, ['valves_removed']), ...gatewayCards(ctx, d));
 if (m.live?.more) out.push(detailsFold(ctx, detailsOf(d.id), 'device', a => deviceRows(t, a.facts)));
 for (const [data, text] of d.kind === 'switch' || d.holder ? plugLines(t, d) : [])
  out.push(h('p', {class: 'help dv-why', ...data, text}));
 if (d.holder) out.push(h('p', {class: 'help dv-why', 'data-pump': '', text: t(ERRORS.shelly_pump_in_manifold)}));
 else if (d.pump) out.push(h('p', {class: 'help dv-why', 'data-pump': '', text: t(ERRORS.shelly_pump_in_use, {on_hub: onHubOf(t, m)})}));
 else if (!ctx.readOnly) out.push(h('div', {class: 'dv-remove'}, button(kit, t('Remove device'), () => ctx.act({action: 'shelly_remove', device: d.id}, {
  title: t('Remove {name}?', {name: deviceName(d, live, t)}),
  text: t('The Hub stops reading and switching the device. The valves of a BLU Gateway stay in their rooms until you remove them under Rooms.'),
  confirm: t('Remove device'), danger: true}), 'danger', 'trash', {'data-remove-device': d.id})));
 return out;
}

/* The Pill: each probe's pipe, read with pill_roles and saved whole with set_pill_roles. */
async function loadPill(id) {
 const run = state.pill = {id, loading: true, answer: null, chosen: {}, error: null, errors: {}, busy: false, done: false};
 redraw();
 try {
  const answer = await state.ctx.action('pill_roles', {device: id});
  if (state.pill !== run) return;
  run.answer = answer;
  for (const p of answer.probes || []) run.chosen[p.c] = p.role || '';
 } catch (e) { if (state.pill === run) run.error = e.text; }
 if (state.pill === run) { run.loading = false; redraw(); }
}
/* A probe's component number is 100..299 (a real Pill's probe is temperature:200): "Probe 1" for 100 and 200, "Probe 2"
   for 101 and 201, never "Probe 101". The same rule as the E32 page (data/html/shelly.js). */
const probeNumber = c => (c - 100) % 100 + 1;
function pillCard(ctx, d) {
 const {kit, t, lang} = ctx, {h} = kit, p = state.pill;
 const head = {title: t('Probe roles'), icon: 'probe', summary: t('Choose the place of each probe.'), data: {card: 'roles'}};
 const more = kit.more(t('To keep the water at the manifold below its limit, a probe must sit on the manifold. A probe on the supply only measures.'), ctx.lang);
 // Reading the probes is an action, and actions are for administrators (CONTRACT-1.4.1 §3).
 if (ctx.readOnly) return card(kit, head, more);
 if (!p || p.id !== d.id) queueMicrotask(() => { if (state.screen === 'device/' + d.id && state.pill?.id !== d.id) loadPill(d.id); });
 const body = [];
 if (!p || p.id !== d.id || p.loading) body.push(h('div', {role: 'status', 'aria-label': t('Probe roles')}, kit.skeleton('rows', 2)));
 else if (p.error && !p.answer) body.push(kit.inlineError(p.error), kit.button(t('Try again'), () => loadPill(d.id), 'text', {'data-retry': ''}));
 else {
  const a = p.answer, used = a.in_use || {}, probes = a.probes || [];
  if (p.done) body.push(h('div', {class: 'dv-done', 'data-done': 'roles'}, kit.notice(t('Probe roles saved.'), 'success')));
  body.push(errorLine(kit, p.error));
  if (!probes.length) body.push(h('p', {class: 'help', text: t('The Pill reports no probes yet.')}));
  const fields = h('div', {class: 'fields'});
  for (const probe of probes) {
   const mine = p.chosen[probe.c] || '', held = probe.role && used[probe.role] && mine === probe.role && (a.roles || {})[probe.c] === probe.role;
   const kept = held && a.held?.[probe.role];  // a manifold keeps this probe: said by the manifold, never by its handle
   const now = probe.health === 'ok' && typeof probe.t_c === 'number' ? kit.degrees(probe.t_c, '°C', lang) : t(PROBE_HEALTH[probe.health] || PROBE_HEALTH.waiting);
   const taken = new Set(Object.entries(p.chosen).filter(([c, r]) => r && Number(c) !== probe.c).map(([, r]) => r));
   const api = kit.fields.select({key: `role:${probe.c}`, label: t('Probe {n}', {n: probeNumber(probe.c)}), value: mine, hass: ctx.hass, disabled: ctx.readOnly || held || p.busy,
    help: kept ? `${kit.together(now)} · ${t(ERRORS.shelly_probe_in_manifold)}`
     : held ? `${kit.together(now)} · ${t('A manifold or radiator group measures with this probe. Change it first{on_hub}.', {on_hub: onHubOf(t, a)})}` : kit.together(now),
    options: [{value: '', label: t('Not used')}, ...(a.choices || []).map(role => ({value: role, label: kept && role === probe.role ? keptWords.probe(t, kept) : pipeOf(role, t)}))],
    onChange: v => { p.chosen[probe.c] = v; p.done = false; delete p.errors[probe.c]; redraw(); }});
   for (const option of api.el.querySelectorAll('option')) if (option.value && taken.has(option.value)) option.disabled = true;
   if (p.errors[probe.c]) api.setError(p.errors[probe.c]);
   api.el.dataset.probe = String(probe.c);
   fields.append(api.el);
  }
  body.push(fields);
  const changed = probes.some(x => (p.chosen[x.c] || '') !== ((a.roles || {})[x.c] || ''));
  if (probes.length) body.push(h('div', {class: 'dv-actions'}, kit.button(p.busy ? t('Saving…') : t('Save probe roles'), () => saveRoles(d.id), 'filled',
   {disabled: ctx.readOnly || p.busy || !changed, 'data-save-roles': ''})));
 }
 return card(kit, head, more, ...body);
}
async function saveRoles(id) {
 const p = state.pill;
 if (!p?.answer || p.busy) return;
 const roles = Object.fromEntries((p.answer.probes || []).map(x => [String(x.c), p.chosen[x.c] || null]));
 p.busy = true; p.error = null; p.errors = {}; p.done = false; redraw();
 try {
  const r = await state.ctx.action('set_pill_roles', {device: id, roles});
  if (state.pill !== p) return;
  p.answer = {...p.answer, roles: r.roles || {}, probes: p.answer.probes.map(x => ({...x, role: (r.roles || {})[x.c] || null}))};
  for (const x of p.answer.probes) p.chosen[x.c] = x.role || '';
  p.done = true;
 } catch (e) {
  if (state.pill !== p) return;
  const m = /^role:(\d+)$/.exec(e.field || '');
  if (m) p.errors[m[1]] = e.text; else p.error = e.text;
 }
 p.busy = false; redraw();
}

/* One name, one Rename (SH-NAME-3): a device's `label`, a valve's `name`; an empty field means the standard name. The pencil opens
   one field with Save and Cancel; the 32 bytes are counted and said before anything is sent; the Hub's refusal shows in the row.
   A save never changes an id, a key, a unique id or an entity id: only the name the screens show. */
const nameKey = (d, v) => (v ? `valve:${d.n}:${v.id}` : `device:${d.id}`);
const closeRename = () => { state.rename = null; redraw(); };
function openRename(key, own) {
 state.rename = {key, value: own, busy: false, error: null};
 redraw();
 queueMicrotask(() => state.root?.querySelector('[data-fk="rename"]')?.focus());
}
async function renameTo(d, v, name) {
 const ctx = state.ctx;
 if (!ctx || ctx.readOnly) return;
 const key = nameKey(d, v), run = state.rename = {value: name, ...(state.rename?.key === key ? state.rename : {}), key, busy: true, error: null};
 redraw();
 try {
  await ctx.action(v ? 'valve_rename' : 'shelly_rename', v ? {gateway: d.n, valve: v.id, name} : {device: d.id, name});
 } catch (e) { if (state.rename === run) { run.busy = false; run.error = e.text; redraw(); } return; }
 state.rename = null;
 state.flash = {kind: 'rename', done: 'renamed', make: t => t('Name saved.')};
 ctx.reload();  // the screen reads the Hub again: the new name, and the standard text when the name was emptied
}
// The pencil of a row: opens or closes the field of that row.
function renameButton(ctx, d, v, name, own) {
 const key = nameKey(d, v), open = state.rename?.key === key;
 return ctx.kit.h('button', {type: 'button', class: 'btn icon', 'aria-label': ctx.t('Rename {name}', {name}), title: ctx.t('Rename'), 'aria-expanded': String(open),
  'data-rename-open': key, on: {click: () => (open ? closeRename() : openRename(key, own))}}, icon(ctx.kit, 'pencil', 22));
}
// The open field: the standard name as placeholder, the bytes counted in words, Save (only for a name the Hub takes), Cancel.
function renameBox(ctx, d, v, own, standard) {
 const {kit, t} = ctx, {h} = kit, r = state.rename, valve = !!v;
 const field = kit.fields.text({key: 'rename', label: t('New name'), value: r.value, hass: ctx.hass, placeholder: own ? '' : standard, disabled: r.busy,
  help: t('Leave the field empty to use the standard name.'), onChange: x => { r.value = x; r.error = null; check(); }});
 const count = h('p', {class: 'help dv-bytes', 'data-bytes': '', role: 'status'});
 const save = kit.button(t(r.busy ? 'Saving…' : 'Save'), () => submit(), 'filled', {'data-rename-save': ''});
 const submit = () => { if (!r.busy && !nameRefused(r.value.trim(), valve)) renameTo(d, v, r.value.trim()); };
 const check = () => {
  const text = r.value.trim(), bad = nameRefused(text, valve);
  count.textContent = t('{n} of 32 bytes', {n: bytes(text)});
  count.dataset.tone = bad ? 'bad' : '';
  field.setError(bad ? t(ERRORS[valve ? 'shelly_valve_name_invalid' : 'shelly_label_invalid']) : '');
  save.disabled = bad || r.busy;
 };
 check();
 return h('form', {class: 'dv-rename', 'data-rename': r.key, on: {submit: e => { e.preventDefault(); submit(); }}}, field.el, count,
  r.error ? kit.inlineError(r.error) : null,
  h('div', {class: 'dv-actions'}, save, kit.button(t('Cancel'), closeRename, 'text', {'data-rename-cancel': '', disabled: r.busy})));
}
// What the gateway or the device calls itself, offered with one button; nothing is stored until it is pressed.
function suggestionBox(ctx, d, v, s) {
 const {kit, t} = ctx, {h} = kit;
 const notes = [s.cut ? t('The name was longer than 32 bytes and was shortened.') : '', s.cleaned ? t('Some characters in the name are not allowed here and were replaced.') : ''].filter(Boolean);
 return h('div', {class: 'dv-suggest', 'data-suggestion': nameKey(d, v)},
  h('p', {class: 'help', text: t(v ? 'The gateway calls this valve “{name}”. Use this name?' : 'The device calls itself “{name}”. Use this name?', {name: s.name})}),
  ...notes.map(text => h('p', {class: 'help', text})),
  ctx.readOnly ? null : kit.button(t('Use this name'), () => renameTo(d, v, s.name), 'outlined', {'data-suggestion-use': nameKey(d, v), disabled: !!state.rename?.busy}));
}
// The device's own name on its screen: the name shown everywhere, a pencil, the field and what the device calls itself.
function nameCard(ctx, d, live) {
 const {kit, t} = ctx, {h} = kit, shown = deviceName(d, live, t), own = d.label || '', key = nameKey(d), s = !own ? live['suggest:' + d.n] : null;
 const top = h('div', {class: 'dv-namerow'}, h('strong', {class: 'dv-name', 'data-name': '', text: shown}), own ? null : kit.chip(t('Standard name'), 'rest'),
  ctx.readOnly ? null : renameButton(ctx, d, null, shown, own));
 return card(kit, {title: t('Name'), icon: KIND_ICON[d.kind] || 'devices', data: {card: 'name'}}, top,
  state.rename?.key === key ? renameBox(ctx, d, null, own, shown) : null, s && state.rename?.key !== key ? suggestionBox(ctx, d, null, s) : null);
}

/* The BLU Gateway: its valves, and the search for the valves paired with it in the Shelly app (SH-FIND-3): the same flow as the
   Hub's own page. It starts with the button (and on "Search again"), shows the Hub's step and the count so far while it runs,
   waits for its real end (at most about three minutes), shows the result by state with one plain sentence per reason, and a new
   search clears the old result at once. */
async function startGatewayScan(d) {
 const ctx = state.ctx;
 if (!ctx || ctx.readOnly) return;
 const run = state.gateway = {id: d.id, n: d.n, running: true, result: null, error: null, timeout: false, lost: 0, until: Date.now() + GATEWAY_MS};
 redraw();
 const alive = () => state.gateway === run && run.running && state.root?.isConnected && state.screen === 'device/' + d.id;
 try { await ctx.action('gateway_scan', {gateway: d.n}); } catch (e) { if (state.gateway === run) { run.running = false; run.error = e.text; redraw(); } return; }
 while (alive()) {
  await sleep(POLL_GATEWAY_MS);
  if (!alive()) break;
  try {
   const r = await state.ctx.action('gateway_scan_result', {gateway: d.n});
   if (state.gateway !== run) return;
   // "none": the Hub knows no search of this gateway (not started yet, expired); five answers in a row end the wait.
   run.lost = r.state === 'none' ? run.lost + 1 : 0;
   if (r.state !== 'none') run.result = r;
   if (r.done) run.running = false;
   else if (run.lost >= 5 || Date.now() >= run.until) { run.running = false; run.timeout = true; }
  } catch (e) { if (state.gateway !== run) return; run.running = false; run.error = e.text; }
  if (state.screen === 'device/' + d.id) redraw();
 }
 if (state.gateway === run) run.running = false;
}
// The sentences under a finished or partly finished search: one per reason (and per valve where it is about one valve).
function searchNotes(t, r, rowIds) {
 const out = new Set();
 for (const p of r.problems || []) if (!(p.id != null && rowIds.has(p.id) && (p.step === 'ids' || p.step === 'names'))) out.add(problemWord(t, p));
 if (!(r.problems || []).length && (r.state === 'partial' || r.state === 'failed')) out.add(problemWord(t, {step: '', error: r.error || 'timeout'}));
 if (r.list_missed) out.add(t('The gateway\'s list did not show these valves, but they answered when asked by number.'));
 for (const n of (r.unsupported_ids || []).slice(0, 4)) out.add(t('The gateway has a valve with number {n} that the Hub cannot use. The Hub supports 200 to 299.', {n}));
 return [...out];
}
// What a found valve says about its name (shortened, replaced, unread) and about its own problem.
function foundNotes(t, v, r) {
 const out = [];
 if (v.name_cut) out.push(t('The name was longer than 32 bytes and was shortened.'));
 if (v.name_cleaned) out.push(t('Some characters in the name are not allowed here and were replaced.'));
 if (v.name_unread) out.push(t('The Hub could not read the name of valve {n}. The valve is listed without a name. You can still add it.', {n: v.id}));
 for (const p of r?.problems || []) if (p.id === v.id && (p.step === 'ids' || p.step === 'names')) out.push(problemWord(t, p));
 return [...new Set(out)];
}
function gatewayCards(ctx, d) {
 const {kit, t, model: m} = ctx, {h} = kit, live = m.live?.shelly || {}, max = m.max_valves, valves = d.valves || [];
 const full = valves.length >= max;
 const list = h('div', {class: 'card list dv-inner', 'data-list': 'valves'});
 for (const v of valves) {
  const key = `${d.n}:${v.id}`, health = live[key], name = valveName(d, v, live, t), own = v.name || '', s = !own ? live['suggest:' + key] : null;
  const bad = health && !['ok', 'waiting'].includes(health), open = state.rename?.key === nameKey(d, v);
  list.append(item(kit, {name: 'valve', label: name, data: {valve: key}, lines: [live['room:' + key] ? t('room: {room}', {room: live['room:' + key]}) : '', v.holder ? keptWords.valve(t, v.holder) : ''],
   chips: [VALVE_HEALTH[health] ? [t(VALVE_HEALTH[health]), problem(bad), bad ? 'alert' : null] : null],
   trailing: ctx.readOnly ? null : h('span', {class: 'dv-acts'}, renameButton(ctx, d, v, name, own), kit.iconButton('close', t('Remove {valve}', {valve: name}), () => ctx.act({action: 'valves_remove', valves: [key]}, {
    title: t('Remove {name}?', {name}),
    text: t('The Hub stops reading and driving these valves. A valve in a room stays there until you remove it under Rooms → the room → Set up this room → Valves.'),
    confirm: t('Remove'), danger: true}), {'data-remove-valve': key}))}));
  if (open) list.append(renameBox(ctx, d, v, own, name));
  else if (s) list.append(suggestionBox(ctx, d, v, s));
  if (m.live?.more) list.append(detailsFold(ctx, detailsOf(d.id), String(v.id), a => valveRows(t, a.valves[v.id] || {}, ctx.lang)));
 }
 if (!valves.length) list.append(h('p', {class: 'help dv-none', text: t('No valves yet.')}));
 const from = {id: d.id, name: deviceName(d, live, t)};
 const byNumber = kit.button(t('Add valve'), () => { state.prefill = {gateway: String(d.n)}; state.valveFrom = from; ctx.navigate('#devices/valve-add'); }, 'text',
  {disabled: ctx.readOnly || full, 'data-add-valve': d.id});
 const valvesCard = card(kit, {title: t('Valves'), icon: 'valve', data: {card: 'valves'}}, list,
  full ? h('p', {class: 'help dv-full', text: t('A gateway takes at most 5 valves.')}) : null, h('div', {class: 'dv-actions'}, byNumber));
 // A valve just added by its number: the Hub asks the gateway for its name; read the screen once more to offer it.
 const w = state.nameWatch;
 if (w && w.id === d.id) {
  state.nameWatch = null;
  const added = valves.find(v => v.id === w.valve);
  if (added && !added.name && !live[`suggest:${d.n}:${added.id}`]) setTimeout(() => { if (state.screen === 'device/' + d.id && state.root?.isConnected) state.ctx?.reload(); }, 6000);
 }
 // The search.
 const g = state.gateway?.id === d.id ? state.gateway : null, r = g?.result, running = !!g?.running, body = [];
 const look = button(kit, t(running ? 'Searching…' : g ? 'Search again' : 'Look for valves at the gateway'), () => startGatewayScan(d), 'filled', 'magnify',
  {disabled: ctx.readOnly || full || running, 'data-gateway-scan': d.id});
 const found = r ? (r.valves || []) : [], count = found.length, rowIds = new Set(found.map(v => v.id));
 body.push(h('div', {class: 'dv-actions'}, look));
 if (g?.error) body.push(kit.inlineError(g.error));
 else if (running) body.push(h('div', {class: 'dv-status', 'data-status': 'looking'}, kit.statusLine(!r ? t('Searching…')
  : t(STEPS[r.step] || STEPS.list) + (count ? ' ' + t(count === 1 ? 'Found {n} valve so far.' : 'Found {n} valves so far.', {n: count}) : ''), 'accent')));
 else if (g?.timeout) body.push(h('div', {'data-status': 'slow'}, kit.statusLine(t('The search is taking longer than expected. Search again in a moment.'), 'attention')));
 else if (r) {
  const word = r.state === 'ok' ? (count ? t(count === 1 ? 'Found {n} valve.' : 'Found {n} valves.', {n: count}) : t('The gateway reports no paired valves. Pair them in the Shelly app first.'))
   : r.state === 'partial' && count ? t(count === 1 ? 'Found {n} valve, but the search could not be finished:' : 'Found {n} valves, but the search could not be finished:', {n: count})
   : t('No valves found:');
  body.push(h('div', {'data-status': r.state === 'ok' && !count ? 'none' : r.state}, kit.statusLine(word, r.state === 'ok' ? 'rest' : 'attention')));
  for (const text of searchNotes(t, r, rowIds)) body.push(h('div', {'data-problem': ''}, kit.statusLine(text, 'attention')));
  if (r.state !== 'ok' || !count) body.push(h('p', {class: 'help', 'data-hint': 'by-number', text: t('You can still add a valve by its number: use “Add valve”.')}));
 }
 if (count && (r || running)) {
  const room = !full && !r.full && !running;
  body.push(h('p', {class: 'help', text: running ? t('Valves found so far can be added when the search is over.') : room ? t('Tap a valve to add it.') : t('A gateway takes at most 5 valves.')}));
  const rows = h('div', {class: 'card list dv-inner', 'data-list': 'found-valves'});
  for (const v of found) {
   const shown = v.display ? (v.name ? v.display : standardName(v.display, t)) : t('Valve {id}', {id: v.id}) + (v.name ? ` · ${v.name}` : '');
   rows.append(item(kit, {name: 'valve', label: shown, data: {'found-valve': v.id}, lines: foundNotes(t, v, r),
    chips: [v.known ? [v.known_as ? t('Already in the list as “{name}”', {name: v.known_as}) : t('Already in the list'), 'rest', 'check'] : null],
    disabled: v.known || !room || ctx.readOnly,
    onClick: () => { state.prefill = {gateway: String(d.n), valve: v.id, name: v.name || '', flags: {cut: !!v.name_cut, cleaned: !!v.name_cleaned, unread: !!v.name_unread}}; state.valveFrom = from; ctx.navigate('#devices/valve-add'); }}));
  }
  body.push(rows);
 } else if (running && !count) body.push(kit.skeleton('rows', 2));
 return [valvesCard, kit.h('section', {class: 'ot-card dv-search', 'data-card': 'search'}, ...body)];
}
// What the add form says about a valve the search found: the gateway's name is offered in the field (saving is the owner's OK).
function valveNotes(ctx, fill) {
 const {kit, t} = ctx, {h} = kit;
 if (!fill?.name && !fill?.flags?.unread) return null;
 const lines = fill.name ? [t('The gateway calls this valve “{name}”. Use this name?', {name: fill.name})] : [];
 if (fill.flags?.cut) lines.push(t('The name was longer than 32 bytes and was shortened.'));
 if (fill.flags?.cleaned) lines.push(t('Some characters in the name are not allowed here and were replaced.'));
 if (fill.flags?.unread) lines.push(t('The Hub could not read the name of valve {n}. The valve is listed without a name. You can still add it.', {n: fill.valve}));
 return h('div', {class: 'dv-suggest', 'data-found-name': ''}, ...lines.map(text => h('p', {class: 'help', text})));
}

/* ---- #devices/zigbee (1.4.14): the Zigbee devices paired with the Hub, as GET /radio/devices tells them; read-only ---- */
const ZIGBEE_STATE = {off: 'Zigbee is off.', starting: 'Zigbee is starting.', failed: 'Zigbee does not work.', radio_needs_update: 'Zigbee does not work.',
 no_radio: 'Zigbee does not work.'};
const DOWN = ['failed', 'no_radio', 'radio_needs_update'];
// HA1 and HA7: what is wrong, what carries on and what you do. The pairing with all of them lost: pairing again is what helps.
const pairingLost = z => z.state === 'failed' && z.reason === 'network_gone';
const MEANWHILE = {thermometer: 'A room with only a Zigbee thermometer asks for no heat after half an hour.', valve: 'Your Zigbee valves keep the last temperature they got.'};
function zigbeeNotice(z) {
 if (pairingLost(z)) return ['The Hub lost the pairing with your Zigbee devices. Pair them again on the Hub. Their rooms stay.'];
 if (!DOWN.includes(z.state)) return [ZIGBEE_STATE[z.state]];
 return [ZIGBEE_STATE[z.state], 'Bluetooth and the boiler carry on as usual.', z.state === 'radio_needs_update' ? 'The radio chip of this Hub needs new software first.'
  : z.reason === 'record_unreadable' ? 'The Hub cannot read its list of Zigbee devices. It removes nothing.' : 'Restart the Hub.'];
}
// What a device's row says of it: why it does nothing now, else for a valve what it regulates with.
function zigbeeNotes(t, d) {
 const valve = d.kind === 'valve';
 if (d.problem === 'found') return ['This device has no room yet, so it does nothing.', valve ? 'You choose the room of this valve on the Hub.'
  : 'Choose this thermometer in a room, under Temperature sources.'].map(x => t(x));
 const why = {pair_again: 'The Hub cannot reach this device any more. Pair it again.', leaving: 'Being removed',
  unknown: 'The Hub does not know yet how this device is doing. Wait a moment.', radio: 'Zigbee does not work.',
  silent: valve ? 'The Hub has not heard this valve for a while. Check its battery and its distance.' : 'The Hub has not heard this thermometer for a while. Check its battery and its distance.',
  no_answer: 'The valve did not answer twice in a row. Check its battery and its distance.',
  stays_off: 'This valve is off and does not take what the Hub sets. Switch it on again at the valve itself.'}[d.problem]
  || (valve ? 'This valve regulates with its own temperature sensor.' : '');
 return [why && t(why), valve && d.problem === 'no_answer' && t('After a restart of the radio chip a valve can stay away for over an hour.')].filter(Boolean);
}
const zigbeeHeard = (t, s) => (typeof s !== 'number' ? null : s < 60 ? t('Last heard {n} s ago', {n: s}) : s < 3600 ? t('Last heard {n} min ago', {n: Math.floor(s / 60)})
 : t('Last heard {n} h ago', {n: Math.floor(s / 3600)}));
function zigbeeLine(ctx) {
 const {t} = ctx, z = ctx.model.live.zigbee;
 if (pairingLost(z) && z.devices.length) return t('Pair them again on the Hub.');
 return ZIGBEE_STATE[z.state] && (z.state !== 'off' || z.devices.length) ? t(ZIGBEE_STATE[z.state]) : z.devices.length ? t('{n} paired', {n: z.devices.length}) : t('No Zigbee devices yet.');
}
function zigbeeScreen(ctx) {
 const {kit, t, lang, model: m} = ctx, {h} = kit, z = m.live?.zigbee, out = [head(ctx, t('Zigbee devices'))];
 if (!z) return [...out, kit.notice(t(ERRORS.e32_settings_update_required), 'info')];
 const said = h('div', {'data-zigbee-said': ''});
 const go = ctx.readOnly ? null : button(kit, t('Open the Hub'), async () => {
  go.disabled = true; said.replaceChildren();
  try { const answer = await ctx.action('hub_devices_page', {}); if (answer?.url) window.open(answer.url, '_blank', 'noopener'); }
  catch (e) { said.replaceChildren(errorLine(kit, e?.text || '') || ''); }
  go.disabled = false;
 }, 'outlined', null, {'data-zigbee-open': ''});
 // HA6: the button directly under the sentence that names it; a reader has no button.
 out.push(h('p', {class: 'help', 'data-zigbee-pair': '', text: [t('You pair on the Hub\'s own page.'), go && t('Open it with the button below, then choose Settings, then Devices.')].filter(Boolean).join(' ')}));
 if (go) out.push(h('div', {class: 'dv-toolbar'}, go));
 out.push(said);
 // A reason this version does not know keeps the plain sentences of the state.
 const down = DOWN.includes(z.state);
 if ((z.devices.length || down) && ZIGBEE_STATE[z.state]) out.push(h('div', {'data-zigbee-state': z.state}, kit.notice(zigbeeNotice(z).map(x => t(x)).join(' '), down ? 'warning' : z.state === 'starting' ? 'info' : 'warning')));
 if (down && MEANWHILE[z.meanwhile]) out.push(h('p', {class: 'help', 'data-zigbee-meanwhile': '', text: t(MEANWHILE[z.meanwhile])}));
 if (!z.devices.length) return down ? out : [...out, h('div', {class: 'ot-card'}, kit.empty({icon: 'devices', text: zigbeeLine(ctx)}))];
 // While none of them works the notice says it once: a row then has no reading and no "heard" beside it (HA7).
 out.push(h('div', {class: 'card list', 'data-list': 'zigbee'}, ...z.devices.map(d => item(kit, {
  name: d.kind === 'valve' ? 'valve' : 'thermometer', label: d.shown, data: {zigbee: d.name},
  lines: [d.room || (d.problem === 'found' ? null : t('No room yet')), ...(down ? [] : zigbeeNotes(t, d)), d.tested || down ? null : t('We have not tested this device ourselves. It may work.')],
  value: down || d.measured == null ? '' : kit.degrees(d.measured, d.unit, lang),
  chips: [d.battery == null ? null : [t('battery {value}', {value: `${d.battery} %`}), problem(d.battery < (m.live.battery_limit ?? 20))],
   down || d.heard_s == null ? null : [zigbeeHeard(t, d.heard_s), 'rest']]}))));
 return out;
}

 return {shellyScreen, deviceScreen, valveNotes, sensorDetails, zigbeeScreen, zigbeeLine};
};
// Hand this part to its section (emthera-settings-devices.js), which registers once every part of it is here.
(window.OpenThermostatSettingsParts ||= {})["devices_shelly"] = {build, texts: TEXTS, errors: ERRORS};
window.dispatchEvent(new CustomEvent('openthermostat-settings-part', {detail: "devices_shelly"}));
