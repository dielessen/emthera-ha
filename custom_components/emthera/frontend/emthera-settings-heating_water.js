/* Heating and boiler, part Supply and return (1.4.14, EISEN-EIGEN-SENSOR-AANVOER-RETOUR-1414 stap 5, H1): on a Hub that has the choice
   (GET /config/water) the row "Supply and return" opens #heating/water: per pipe the boiler, a free probe of a Shelly Pill or a
   temperature sensor of Home Assistant, with what the sensor and the boiler say now. The sensor only shows: nothing in the heating
   reads it. The Hub keeps the choice and refuses; own_water.py reads and writes it and holds the sentences (own_water.WORDS, word for
   word: test_own_water.py). Loaded by the panel with the other section modules (settings.SECTION_MODULES); it hands its screen to
   its section through window.OpenThermostatSettingsParts. */
const TEXTS = {
 nl: {
  'Supply (water to heating)': 'Aanvoer (water naar de verwarming)',
  'Return (water back)': 'Retour (water terug)',
  'See for yourself how warm the water is, while the Hub regulates on what the boiler reports.': 'Zie zelf hoe warm het water is, terwijl de Hub regelt op wat de ketel meldt.',
  'Put the sensor close to the boiler, before the pipe splits. Wrap insulation around it.': 'Zet de sensor dicht bij de ketel, voordat de buis zich splitst. Doe er isolatie omheen.',
  'The return is warmer than the supply. Swap your two choices yourself. The heating itself does not notice it.': 'De retour is warmer dan de aanvoer. Wissel zelf je twee keuzes om. De verwarming merkt er niets van.',
  'Your earlier choice cannot be read. Choose again.': 'Je eerdere keuze is niet te lezen. Kies opnieuw.',
  'The Hub could not save your choice. Reload the page.': 'De Hub kon je keuze niet opslaan. Laad de pagina opnieuw.',
  'The Hub is waiting for your sensor. You do not have to do anything.': 'De Hub wacht op je sensor. Je hoeft niets te doen.',
  'Your sensor is back and counts after 2 minutes. You do not have to do anything.': 'Je sensor meldt zich weer en telt na 2 minuten. Je hoeft niets te doen.',
  'Your sensor gives no value, so you see the boiler\'s. Check that your sensor is on.': 'Je sensor geeft geen waarde, dus je ziet die van de ketel. Kijk of je sensor aanstaat.',
  'The manifold uses this probe now. Choose another sensor.': 'De verdeler gebruikt deze sonde nu. Kies een andere sensor.',
  'Your sensor\'s device was removed. Choose another sensor.': 'Het apparaat van je sensor is verwijderd. Kies een andere sensor.',
  'Home Assistant cannot send more values. Remove a sensor from a room.': 'Home Assistant kan niet meer waarden sturen. Haal bij een ruimte een sensor weg.',
  'Your sensor gives no value, so there is no temperature now. Check that your sensor is on.': 'Je sensor geeft geen waarde, dus er is nu geen temperatuur. Kijk of je sensor aanstaat.',
  'A floor loop uses this probe now. Choose another sensor.': 'Een vloerlus gebruikt deze sonde nu. Kies een andere sensor.',
  'No value for an hour, so you see the boiler\'s. Check that your sensor is on.': 'Al een uur geen waarde, dus je ziet die van de ketel. Kijk of je sensor aanstaat.',
  'No value for an hour, so there is no temperature now. Check that your sensor is on.': 'Al een uur geen waarde, dus er is nu geen temperatuur. Kijk of je sensor aanstaat.',
  'Your sensor does not give °C, °F or K, so you see the boiler\'s value. Choose another sensor.': 'Je sensor geeft geen °C, °F of K, dus je ziet de waarde van de ketel. Kies een andere sensor.',
  'Your sensor does not give °C, °F or K, so there is no temperature now. Choose another sensor.': 'Je sensor geeft geen °C, °F of K, dus er is nu geen temperatuur. Kies een andere sensor.',
  'Your sensor gives more than {limit}, so you see the boiler\'s value. Check your sensor.': 'Je sensor geeft meer dan {limit}, dus je ziet de waarde van de ketel. Controleer je sensor.',
  'Your sensor gives more than {limit}, so there is no temperature now. Check your sensor.': 'Je sensor geeft meer dan {limit}, dus er is nu geen temperatuur. Controleer je sensor.',
  'Choose two different sensors.': 'Kies twee verschillende sensoren.',
  'The Hub cannot find this probe. Choose another one.': 'De Hub vindt deze sonde niet. Kies een andere.',
  'The manifold already uses this probe. Choose another one.': 'De verdeler gebruikt deze sonde al. Kies een andere.',
  'The choice changed in the meantime. Check it and choose again.': 'De keuze is intussen veranderd. Kijk en kies opnieuw.',
  'The Hub has no memory left for this choice. Your old choice stays.': 'De Hub heeft geen geheugen meer voor deze keuze. Je oude keuze blijft.',
  'The Hub could not confirm the save. Reload the page and check.': 'De Hub kon het opslaan niet bevestigen. Laad de pagina opnieuw en controleer.',
  'The Hub cannot read this sensor. Choose another one.': 'De Hub kan deze sensor niet lezen. Kies een andere.',
  'This sensor comes from the Hub itself. Choose another one.': 'Deze sensor komt van de Hub zelf. Kies een andere.',
  'Choose a temperature sensor.': 'Kies een temperatuursensor.',
  'The Hub gave no answer and your choice is not on it. Try again.': 'De Hub gaf geen antwoord en je keuze staat er niet op. Probeer het opnieuw.',
  'The Hub\'s answer could not be read. Reload the page.': 'Het antwoord van de Hub is niet te lezen. Laad de pagina opnieuw.',
  'Update the Hub first. Then you can choose a sensor here.': 'Werk eerst de Hub bij. Daarna kun je hier een sensor kiezen.',
  'The boiler': 'De ketel',
  'Sensor from Home Assistant': 'Sensor uit Home Assistant',
  'Probe {n} of {name}': 'Sonde {n} van {name}',
  'Your chosen probe (not found)': 'Je gekozen sonde (niet gevonden)',
  'at the manifold': 'bij de verdeler',
  'at a floor loop': 'bij een vloerlus',
  'Temperature sensor': 'Temperatuursensor',
  'Your sensor: {t}': 'Je sensor: {t}',
  'Boiler: {t}': 'Ketel: {t}',
  'Your boiler gives no temperature here.': 'Je ketel geeft hier geen temperatuur.'}};
const ERRORS = {
 water_refused: 'The Hub could not save your choice. Reload the page.',
 water_same_sensor: 'Choose two different sensors.',
 water_unknown_probe: 'The Hub cannot find this probe. Choose another one.',
 water_probe_in_use: 'The manifold already uses this probe. Choose another one.',
 water_ha_list_full: 'Home Assistant cannot send more values. Remove a sensor from a room.',
 water_water_changed: 'The choice changed in the meantime. Check it and choose again.',
 water_storage_full: 'The Hub has no memory left for this choice. Your old choice stays.',
 water_save_unconfirmed: 'The Hub could not confirm the save. Reload the page and check.',
 water_invalid_sensor: 'The Hub cannot read this sensor. Choose another one.',
 water_own_sensor: 'This sensor comes from the Hub itself. Choose another one.',
 water_no_sensor: 'Choose a temperature sensor.',
 water_not_saved: 'The Hub gave no answer and your choice is not on it. Try again.',
 water_unreadable_answer: 'The Hub\'s answer could not be read. Reload the page.',
 water_update_required: 'Update the Hub first. Then you can choose a sensor here.'};
// What the Hub says of a sensor that does not count now (own_water.STATES; 'ok' has no sentence; own_water._reason picks it).
const STATES = {
 waiting: 'The Hub is waiting for your sensor. You do not have to do anything.',
 returning: 'Your sensor is back and counts after 2 minutes. You do not have to do anything.',
 no_value: 'Your sensor gives no value, so you see the boiler\'s. Check that your sensor is on.',
 in_use: 'The manifold uses this probe now. Choose another sensor.',
 gone: 'Your sensor\'s device was removed. Choose another sensor.',
 list_full: 'Home Assistant cannot send more values. Remove a sensor from a room.',
 none: 'Your sensor gives no value, so there is no temperature now. Check that your sensor is on.',
 in_use_loop: 'A floor loop uses this probe now. Choose another sensor.',
 notice: 'No value for an hour, so you see the boiler\'s. Check that your sensor is on.',
 notice_none: 'No value for an hour, so there is no temperature now. Check that your sensor is on.',
 // Home Assistant's own (own_water.sensor_reason): the Hub only hears that there is no value.
 wrong_unit: 'Your sensor does not give °C, °F or K, so you see the boiler\'s value. Choose another sensor.',
 wrong_unit_none: 'Your sensor does not give °C, °F or K, so there is no temperature now. Choose another sensor.',
 too_hot: 'Your sensor gives more than {limit}, so you see the boiler\'s value. Check your sensor.',
 too_hot_none: 'Your sensor gives more than {limit}, so there is no temperature now. Check your sensor.'};
const SIDES = [['supply', 'Supply (water to heating)'], ['return', 'Return (water back)']];

// The choices of one pipe: the boiler, the free probes (and the chosen one, also when it is gone or in use), a sensor of Home Assistant.
function choices(t, live, chosen) {
 const probes = live.probes || [];
 const named = p => t('Probe {n} of {name}', {n: (p.c - 100) % 100 + 1, name: p.name || 'The Pill'});   // as the Hub's own page numbers them
 // A probe in use is not to be chosen, and says who has it (the Hub's own words); the chosen one stays as it is.
 const taken = p => p.busy && p.key !== chosen;
 const why = p => (p.at === 'manifold' ? t('at the manifold') : p.at === 'loop' ? t('at a floor loop') : '');
 const list = [{value: 'boiler', label: t('The boiler')}, ...probes.map(p => ({value: p.key, disabled: taken(p),
  label: named(p) + (taken(p) && why(p) ? ' · ' + why(p) : '')}))];
 if (String(chosen).startsWith('probe:') && !probes.some(p => p.key === chosen)) list.push({value: chosen, label: t('Your chosen probe (not found)')});
 return [...list, {value: 'ha', label: t('Sensor from Home Assistant')}];
}

function water(ctx) {
 const {kit, t, model: m, values: v, lang} = ctx, {h} = kit, live = m.live || {};
 const degrees = c => `${c.toLocaleString(lang, {maximumFractionDigits: 1})} ${live.unit}`;
 const line = (text, data) => h('p', {class: 'help', ...data, text: kit.together(text)});
 const cards = SIDES.map(([side, title], i) => {
  const now = live.now?.[side] || {}, saved = m[side];
  const picker = ctx.field('entity', side + '_sensor', {label: t('Temperature sensor'), choices: live.sensors || [], onChange: () => show()});
  const select = ctx.field('select', side, {label: t(title), options: choices(t, live, saved), ...(i ? {} : {more: t('Put the sensor close to the boiler, before the pipe splits. Wrap insulation around it.')}),
   onChange: () => show()});
  const said = [typeof now.sensor === 'number' ? t('Your sensor: {t}', {t: degrees(now.sensor)}) : '',
   typeof now.boiler === 'number' ? t('Boiler: {t}', {t: degrees(now.boiler)}) : now.state ? t('Your boiler gives no temperature here.') : ''].filter(Boolean).join(' · ');
  // What is measured now belongs to the saved choice: it goes while another one is chosen and not saved yet.
  const measured = [said ? line(said, {'data-now': side}) : null, STATES[now.state] ? kit.notice(t(STATES[now.state], /^too_hot/.test(now.state) ? {limit: degrees(live.highest)} : {}), 'warning') : null].filter(Boolean);
  const show = () => {
   const other = v[side] !== saved || (saved === 'ha' && v[side + '_sensor'] !== m[side + '_sensor']);
   picker.hidden = v[side] !== 'ha';
   for (const part of measured) part.hidden = other;
  };
  show();
  return kit.card({cls: 'form ht-plain', data: {side}}, h('div', {class: 'fields'}, select, picker), ...measured);
 });
 return h('div', {class: 'ht-stack ht-water'},
  live.unreadable ? kit.notice(t('Your earlier choice cannot be read. Choose again.'), 'warning') : null,
  live.swapped ? kit.notice(t('The return is warmer than the supply. Swap your two choices yourself. The heating itself does not notice it.'), 'warning') : null,
  line(t('See for yourself how warm the water is, while the Hub regulates on what the boiler reports.'), {'data-shows-only': ''}), ...cards);
}

const CSS = `.ht-water [hidden]{display:none}.ht-water .notice{margin-top:var(--ot-s2)}.ht-water>.help{margin:0}.ht-water .form>:is(.help,.notice):last-child{margin-bottom:var(--ot-s4)}
.ht-water :is(.label,select.input,input.input,.pick-name){font-size:16px}.ht-water :is(.help,.ot-more-text,.notice p){font-size:14px}
.ht-water :is(select.input,input.input){min-height:44px}`;

// Hand this part to its section (emthera-settings-heating.js), which registers once every part of it is here.
(window.OpenThermostatSettingsParts ||= {})["heating_water"] = {water, css: CSS, texts: TEXTS, errors: ERRORS};
window.dispatchEvent(new CustomEvent('openthermostat-settings-part', {detail: "heating_water"}));
