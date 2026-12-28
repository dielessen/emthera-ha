/* The settings panel's section Notifications (1.4.1, HA-INSTELPANEEL-FASE2.nl.md 3.5): two questions, each on its own
   calm screen. #notifications: one status line (where messages go now) and two rows; #notifications/people: "Who gets
   messages", a row per person; #notifications/person/<person>: one person's phone and the tick "Also messages about
   the house"; #notifications/house: "Which messages", the house (its switch and, while on, the messages in two groups
   with what causes each) and the rooms (a row per room with its summary and, while on, who gets its messages; a room's
   messages and their recipients are set on the room screen, #room/<id>, which saves the recipients through this
   section's item room/<id>, 1.4.2). Backend settings_notifications.py (one item per screen, its own token; CONTRACT-1.4.1, the
   S-NOTIFY-BACKEND report); the kit and the core: emthera-settings-kit.js, emthera-settings.js. Words:
   Configure's for the same settings, the backend's cause sentences (glossary block 1.4.1 NOTIFY-BACKEND), word for
   word (test/ha-settings-texts.test.cjs). */
const TEXTS = {
 nl: {
  'Notifications': 'Meldingen',
  'By default only the message about boiler faults and Hub stops is on. You switch on the rest yourself.': 'Standaard staat alleen het bericht over ketelstoringen en stops van de Hub aan. De rest zet je zelf aan.',
  'Who gets messages': 'Wie krijgt berichten',
  'Each person\'s phone, and whether they also get the messages about the house.': 'De telefoon van elke persoon, en of die ook de meldingen over het huis krijgt.',
  'The phone or app that gets this person\'s messages.': 'De telefoon of app die de berichten van deze persoon krijgt.',
  'Which messages': 'Welke berichten',
  'Messages about the house and about each room.': 'Berichten over het huis en over elke ruimte.',
  'No people in Home Assistant yet.': 'Nog geen personen in Home Assistant.',
  'House: on': 'Huis: aan',
  'House: off': 'Huis: uit',
  'no rooms': 'geen ruimtes',
  '1 room': '1 ruimte',
  '{n} rooms': '{n} ruimtes',
  'There are no people in Home Assistant yet. Add a person under Settings → People, then choose their phone here.': 'Er zijn nog geen personen in Home Assistant. Voeg een persoon toe onder Instellingen → Personen en kies daarna hier de telefoon.',
  'No phone': 'Geen telefoon',
  '{name} (Home Assistant app)': '{name} (Home Assistant-app)',
  '{service} (not found)': '{service} (niet gevonden)',
  'Also house messages': 'Ook huisberichten',
  'Phone or app': 'Telefoon of app',
  'Choose No phone to stop messages to a phone; they then show in Home Assistant.': 'Kies Geen telefoon om geen berichten meer naar een telefoon te sturen; ze verschijnen dan in Home Assistant.',
  'Suggested: the app on {name}\'s own phone. Choose Save to use it.': 'Voorgesteld: de app op de eigen telefoon van {name}. Kies Opslaan om hem te gebruiken.',
  'Suggested phone not saved yet': 'Voorgestelde telefoon nog niet opgeslagen',
  'This phone is no longer in Home Assistant: the messages show in Home Assistant until you choose another one.': 'Deze telefoon is niet meer in Home Assistant: de berichten verschijnen in Home Assistant tot je een andere kiest.',
  'Also messages about the house': 'Ook meldingen over het huis',
  '{name} gets the messages about the house too.': '{name} krijgt ook de meldingen over het huis.',
  'Off: {name} gets no messages about the house. Only boiler faults and Hub stops still come, while nobody is ticked.': 'Uit: {name} krijgt geen meldingen over het huis. Alleen ketelstoringen en stops van de Hub komen nog, zolang niemand is aangevinkt.',
  'The house': 'Het huis',
  'Notify about the house': 'Meldingen over het huis',
  'Off: no messages about the house.': 'Uit: geen berichten over het huis.',
  'They go to: {people}.': 'Ze gaan naar: {people}.',
  '{name} (no phone: in Home Assistant)': '{name} (geen telefoon: in Home Assistant)',
  'Nobody gets these yet: switch on “Also messages about the house” for a person under Who gets messages.': 'Nog niemand krijgt deze: zet bij een persoon onder Wie krijgt berichten “Ook meldingen over het huis” aan.',
  'Only boiler faults and Hub stops now go to everyone with a phone. For the rest, tick a person under Who gets messages.': 'Alleen ketelstoringen en stops van de Hub gaan nu naar iedereen met een telefoon. Voor de rest vink je een persoon aan onder Wie krijgt berichten.',
  'Messages about the whole house, day and night, also when nobody is home.': 'Berichten over het hele huis, dag en nacht, ook als niemand thuis is.',
  'Problems': 'Problemen',
  'Maintenance': 'Onderhoud',
  'Rooms': 'Ruimtes',
  'A room\'s messages, and who gets them, are set on its own screen.': 'De meldingen van een ruimte, en wie ze krijgt, stel je in op haar eigen scherm.',
  'The Hub has not reported any rooms yet.': 'De Hub heeft nog geen ruimtes gemeld.',
  'The rooms could not be read. Reload the page.': 'De ruimtes konden niet worden gelezen. Laad de pagina opnieuw.',
  'Boiler fault': 'Ketelstoring',
  'The Hub is out of reach for 10 minutes': 'De Hub is 10 minuten niet bereikbaar',
  'The Hub waits for your confirmation to control the boiler': 'De Hub wacht op je bevestiging om de ketel te regelen',
  'A room is below 8 °C': 'Een ruimte is onder 8 °C',
  'Water pressure low': 'Waterdruk te laag',
  'Boiler asks for service': 'Ketel vraagt om onderhoud',
  'The boiler itself says that service is needed.': 'De ketel meldt zelf dat er onderhoud nodig is.',
  'New version of the Hub software or of this integration': 'Nieuwe versie van de Hub-software of van deze integratie',
  'Daily backup of the Hub settings keeps failing': 'Dagelijkse back-up van de Hub-instellingen mislukt steeds',
  'The Hub can control the heating by its own plan (asks for your confirmation once)': 'De Hub kan de verwarming volgens een eigen plan regelen (vraagt één keer je bevestiging)',
  'Season: switch summer mode on or off?': 'Seizoen: zomerstand aan- of uitzetten?',
  'When the boiler reports a fault or the Hub stops controlling it.': 'Zodra de ketel een storing meldt of de Hub stopt met regelen.',
  'A second message follows when it is back.': 'Je krijgt een tweede bericht als hij er weer is.',
  'Until you confirm, the Hub does not keep your house at temperature. Below 8 °C it sometimes runs the boiler low.': 'Tot je bevestigt, houdt de Hub je huis niet op temperatuur. Onder 8 °C laat hij de ketel soms laag stoken.',
  'The message says whether the Hub asks the boiler for heat.': 'In het bericht staat of de Hub de ketel om warmte vraagt.',
  'As soon as the water pressure of the heating is too low.': 'Zodra de waterdruk van de verwarming te laag is.',
  'The boiler shows a maintenance code (an H with a number).': 'De ketel laat een onderhoudscode zien (een H met een nummer).',
  'For the Hub or for this integration. You can install it when it suits you.': 'Voor de Hub of voor deze integratie. Installeren kan wanneer het jou uitkomt.',
  'When there has been no new backup for more than 3 days.': 'Zodra er al meer dan 3 dagen geen nieuwe back-up is.',
  'The Hub can control the heating by its own plan. You confirm once.': 'De Hub kan de verwarming volgens een eigen plan regelen. Jij bevestigt één keer.',
  'Five days above 17 °C outside, or three cold days while summer mode is on.': 'Vijf dagen boven 17 °C buiten, of drie koude dagen terwijl de zomerstand aan staat.',
  'Choose at least one message, or switch notifications off.': 'Kies minstens één bericht, of zet de meldingen uit.',
  'Choose one of the phones in the list.': 'Kies een van de telefoons in de lijst.',
  'Something in the form was not valid. Try again.': 'Iets in het formulier klopte niet. Probeer het opnieuw.',
  'Choose one of the people in the list.': 'Kies een van de personen in de lijst.'
 }};
// The house messages in Configure's words (selector notification_house_kind), and what causes each (the backend's
// CAUSES by cause_key, glossary block 1.4.1 NOTIFY-BACKEND).
const KINDS = {
 boiler_fault: 'Boiler fault',
 e32_offline: 'The Hub is out of reach for 10 minutes',
 awaiting_confirmation: 'The Hub waits for your confirmation to control the boiler',
 frost: 'A room is below 8 °C',
 pressure_low: 'Water pressure low',
 maintenance: 'Boiler asks for service',
 update: 'New version of the Hub software or of this integration',
 backup: 'Daily backup of the Hub settings keeps failing',
 plan_ready: 'The Hub can control the heating by its own plan (asks for your confirmation once)',
 season: 'Season: switch summer mode on or off?'};
const CAUSES = {
 cause_boiler_fault: 'When the boiler reports a fault or the Hub stops controlling it.',
 cause_e32_offline: 'A second message follows when it is back.',
 cause_awaiting_confirmation: 'Until you confirm, the Hub does not keep your house at temperature. Below 8 °C it sometimes runs the boiler low.',
 cause_frost: 'The message says whether the Hub asks the boiler for heat.',
 cause_pressure_low: 'As soon as the water pressure of the heating is too low.',
 cause_maintenance: 'The boiler shows a maintenance code (an H with a number).',
 cause_update: 'For the Hub or for this integration. You can install it when it suits you.',
 cause_backup: 'When there has been no new backup for more than 3 days.',
 cause_plan_ready: 'The Hub can control the heating by its own plan. You confirm once.',
 cause_season: 'Five days above 17 °C outside, or three cold days while summer mode is on.'};
// 1.4.10: an OpenTherm boiler has no H code: the backend names its maintenance row with these keys (label_key, cause_key;
// settings_notifications.OPENTHERM_WORDS, glossary block 1.4.1 NOTIFY-BACKEND).
const OPENTHERM = {maintenance_ot: 'Boiler asks for service', cause_maintenance_ot: 'The boiler itself says that service is needed.'};
const ERRORS = {
 notification_kinds_needed: 'Choose at least one message, or switch notifications off.',
 notification_phone_invalid: 'Choose one of the phones in the list.',
 notification_invalid: 'Something in the form was not valid. Try again.',
 notification_person_invalid: 'Choose one of the people in the list.'};
const CSS = `.nn-page{display:grid;gap:var(--ot-s3)}.nn-status{margin:-4px 0 0}.nn-status:empty{display:none}
.nn-list .row{min-height:72px}.nn-card .ot-card-head{margin-bottom:var(--ot-s1)}
.nn-card .ot-card-head+.field,.nn-card>.field:first-child{border-top:0}.nn-card>.field:first-child{padding-top:0}
.nn-groups>.field{padding-bottom:var(--ot-s2)}.nn-groups .choices{gap:0}.nn-groups .choice{padding:10px 0}
.choice-help{display:block;line-height:var(--ot-line-s)}.nn-groups .choice-label{font-weight:400}
.nn-rows{margin:var(--ot-s2) calc(-1 * var(--ot-s4)) calc(-1 * var(--ot-s4));border-top:1px solid var(--ot-divider)}
.nn-rows .row{min-height:64px}.nn-rows>.ot-empty,.nn-rows>.notice{margin:var(--ot-s3) var(--ot-s4) var(--ot-s4)}
.nn-rows>.ot-skeleton{padding:var(--ot-s3) var(--ot-s4)}
@media(max-width:420px){.nn-rows{margin:var(--ot-s2) calc(-1 * var(--ot-s3)) calc(-1 * var(--ot-s3))}}`;

const none = 'none';  // "No phone" in the select (sent as null)
const person_ = 'person/';
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const say = (ctx, map) => map[ctx.lang] || map.en || '';

// What each screen edits: a person's phone and tick, or the house's switch and messages; the others edit nothing.
function values(m) {
 if ('person' in m) return {phone: m.phone ?? none, house_too: m.house_too === true};
 if ('kinds' in m && 'on' in m) return {on: m.on === true, problems: [...(m.problems || [])], maintenance: [...(m.maintenance || [])]};
 return {};
}

// A phone as this screen says it: "Pixel 8 (Home Assistant app)", "notify.telegram", "… (not found)", "No phone".
function phoneText(t, label, kind) {
 if (!label || !kind) return t('No phone');
 if (kind === 'app') return t('{name} (Home Assistant app)', {name: label});
 if (kind === 'gone') return t('{service} (not found)', {service: label});
 return label;
}

// What the overview loaded (the status) and the rooms, per installation: "Which messages" shows them at once and
// reads them again once per visit (each screen is its own item of settings/get).
const known = new Map(), asked = new WeakMap();
function fetchExtra(ctx, apply) {
 const key = ctx.entry_id, before = known.get(key) || {};
 apply(before);
 if (!asked.has(ctx.model)) {
  const get = item => ctx.hass.callWS({type: 'emthera/settings/get', entry_id: key, section: 'notifications', ...(item ? {item} : {})}).then(r => r.model);
  asked.set(ctx.model, Promise.all([get(null).catch(() => null), get('rooms').catch(() => null)]).then(([status, rooms]) => {
   const now = {status: status?.status ? status : before.status, rooms: rooms || {failed: true}};
   known.set(key, now);
   return now;
  }));
 }
 asked.get(ctx.model).then(apply);
}

// Who gets the house messages, someone without a phone said as such (as the status line says it).
function houseWho(t, overviewModel, problems) {
 if (!overviewModel?.status) return '';
 const s = overviewModel.status, without = new Set(s.without_phone || []), names = s.house_recipients || [];
 // With nobody ticked a boiler fault still reaches every chosen phone.
 if (!names.length && (s.recipients || []).length && (problems || []).includes('boiler_fault'))
  return t('Only boiler faults and Hub stops now go to everyone with a phone. For the rest, tick a person under Who gets messages.');
 return names.length ? t('They go to: {people}.', {people: names.map(n => (without.has(n) ? t('{name} (no phone: in Home Assistant)', {name: n}) : n)).join(', ')})
  : t('Nobody gets these yet: switch on “Also messages about the house” for a person under Who gets messages.');
}

// A group of message kinds as checkboxes, each with what causes it: the value is the chosen kinds in their order.
const kindsField = (kit, t, rows) => o => {
 const {h} = kit, id = 'nn-' + o.key, inputs = [];
 const group = h('div', {class: 'choices', role: 'group', 'aria-labelledby': id + '-label'});
 for (const {kind, cause_key: cause, label_key: label} of rows) {
  const word = OPENTHERM[label] || KINDS[kind], help = CAUSES[cause] || OPENTHERM[cause];
  const input = h('input', {type: 'checkbox', value: kind, disabled: o.disabled, 'data-fk': `${o.key}:${kind}`});
  input.checked = (o.value || []).includes(kind);
  input.addEventListener('change', () => o.onChange?.(inputs.filter(i => i.checked).map(i => i.value)));
  inputs.push(input);
  group.append(h('label', {class: 'choice', 'data-kind': kind}, input, h('span', {class: 'choice-text'},
   h('span', {class: 'choice-label', text: word ? t(word) : kind}),
   help ? h('span', {class: 'choice-help', text: t(help)}) : null)));
 }
 const api = kit.shell('kinds', {...o, id}, group, false);
 api.target = () => group;
 api.focus = () => (inputs.find(i => i.checked) || inputs[0])?.focus();
 api.describe();
 return api;
};

// A field's one help line, rewritten when the field's state changes (the help follows the switch).
const setHelp = (el, text) => { const help = el.querySelector(':scope > .help'); if (help) { help.textContent = text; help.hidden = !text; } };

/* ---- the screens ---- */
// #notifications: where messages go now (the one status line), then the two questions.
function overview(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit, s = m.status || {};
 known.set(ctx.entry_id, {...known.get(ctx.entry_id), status: m});
 const tone = (s.recipients || []).some(r => r.phone_kind === 'gone') ? 'attention' : (s.recipients || []).length ? 'ok' : 'rest';
 const names = [...(s.recipients || []).map(r => r.name), ...(s.without_phone || [])];
 const rooms = (m.rooms_on || []).length;
 const which = `${t(m.house_on ? 'House: on' : 'House: off')} · ${rooms === 0 ? t('no rooms') : rooms === 1 ? t('1 room') : t('{n} rooms', {n: rooms})}`;
 return h('div', {class: 'nn-page', 'data-screen': 'notifications'},
  h('div', {class: 'nn-status', 'data-status': ''}, s.line ? kit.statusLine(say(ctx, s.line), tone) : null),
  h('div', {class: 'card list nn-list'},
   ctx.row({label: t('Who gets messages'), icon: 'account', summary: [names.length ? names.join(', ') : t('No people in Home Assistant yet.')],
    route: '#notifications/people', data: {item: 'people'}}),
   ctx.row({label: t('Which messages'), icon: 'bell', summary: [which], route: '#notifications/house', data: {item: 'house'}})));
}

// #notifications/people: a row per person with the phone and, when on, the label "Also house messages".
function people(ctx) {
 const {kit, t, model: m} = ctx, {h} = kit;
 if (!(m.people || []).length) return h('div', {class: 'nn-page', 'data-screen': 'people'},
  h('div', {class: 'ot-card'}, kit.empty({icon: 'account', text: t('There are no people in Home Assistant yet. Add a person under Settings → People, then choose their phone here.')})));
 return h('div', {class: 'nn-page', 'data-screen': 'people'}, h('div', {class: 'card list nn-list'}, ...m.people.map(p => {
  const row = ctx.row({label: p.name, icon: 'account', summary: [phoneText(t, p.phone_label, p.phone_kind)],
   route: '#notifications/' + person_ + encodeURIComponent(p.person), data: {person: p.person}});
  if (p.house_too) row.querySelector('.row-label').append(kit.chip(t('Also house messages'), 'rest', 'home'));
  return row;
 })));
}

// #notifications/person/<person>: the phone (the suggested app preselected while nothing is chosen) and the tick.
const preselected = new WeakSet();
function person(ctx) {
 const {kit, t, model: m, values: v} = ctx, {h} = kit, name = m.name, suggested = m.suggested?.service;
 // The plan (3.5): the app on the person's own phone stands chosen while nothing is; Save stores it. Once per
 // reading of the model, so Undo goes back to No phone.
 if (m.phone == null && suggested && !ctx.readOnly && !preselected.has(m)) { preselected.add(m); v.phone = suggested; }
 const phones = m.phones || [];
 const options = phones.map(p => ({value: p.service, label: phoneText(t, p.label, p.kind)}));
 const noPhone = {value: none, label: t('No phone')};
 if (suggested && options[0]?.value === suggested) options.splice(1, 0, noPhone); else options.unshift(noPhone);
 const phoneHelp = value => (value === suggested && m.phone == null ? t('Suggested: the app on {name}\'s own phone. Choose Save to use it.', {name})
  : phones.some(p => p.service === value && p.kind === 'gone') ? t('This phone is no longer in Home Assistant: the messages show in Home Assistant until you choose another one.')
   : t('Choose No phone to stop messages to a phone; they then show in Home Assistant.'));
 const houseHelp = on => (on ? t('{name} gets the messages about the house too.', {name}) : t('Off: {name} gets no messages about the house. Only boiler faults and Hub stops still come, while nobody is ticked.', {name}));
 // Leaving with only the suggestion standing (nothing touched): it was a proposal, not your change, so no "Not saved"
 // draft stays behind; the next visit proposes it again. Never a question.
 if (suggested) ctx.guard(() => { if (m.phone == null && v.phone === suggested && v.house_too === (m.house_too === true)) v.phone = none; return null; });
 const phone = ctx.field('select', 'phone', {label: t('Phone or app'), options, help: phoneHelp(v.phone), onChange: value => setHelp(phone, phoneHelp(value))});
 const house = ctx.field('toggle', 'house_too', {label: t('Also messages about the house'), help: houseHelp(v.house_too), onChange: on => setHelp(house, houseHelp(on))});
 return h('div', {class: 'nn-page', 'data-screen': 'person'}, h('div', {class: 'ot-card nn-card'}, phone, house));
}

// #notifications/house: "Which messages": the house, then the rooms (each opens its own screen).
function house(ctx) {
 const {kit, t, model: m, values: v} = ctx, {h} = kit;
 const groups = h('div', {class: 'nn-groups', 'data-kinds': 'house'},
  ctx.field(kindsField(kit, t, m.kinds?.problems || []), 'problems', {label: t('Problems')}),
  ctx.field(kindsField(kit, t, m.kinds?.maintenance || []), 'maintenance', {label: t('Maintenance')}));
 groups.hidden = !v.on;
 let status = null;
 const help = on => (on ? houseWho(t, status, ctx.values.problems) || t('Messages about the whole house, day and night, also when nobody is home.') : t('Off: no messages about the house.'));
 const toggle = ctx.field('toggle', 'on', {label: t('Notify about the house'), help: help(v.on),
  onChange: on => { groups.hidden = !on; setHelp(toggle, help(on)); }});
 const rows = h('div', {class: 'nn-rows', 'data-rooms': ''}, kit.skeleton('rows', 2));
 fetchExtra(ctx, got => {
  if (got.status) { status = got.status; setHelp(toggle, help(ctx.values.on)); }
  if (!got.rooms) return;
  if (got.rooms.failed) { rows.replaceChildren(kit.notice(t('The rooms could not be read. Reload the page.'), 'error')); return; }
  const list = got.rooms.rooms || [];
  rows.replaceChildren(...(list.length ? list.map(r => {
   const route = '#room/' + encodeURIComponent(r.room);
   // The room screen opens with its section "Notifications for this room" open (the rooms module remembers folds).
   // While on: who gets them, in the backend's sentence (1.4.2, recipients per room; chosen on the room screen).
   const who = r.on && r.recipients_line ? [say(ctx, r.recipients_line)] : [];
   return kit.row({label: r.name, summary: [say(ctx, r.summary || {}), ...who], route, data: {room: r.room}, onClick: e => {
    if (e.button || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    const folds = kit.memory('room-folds:' + r.room), shadow = e.currentTarget.getRootNode();
    folds.set({...(folds.get() || {}), notifications: true});
    ctx.navigate(route);
    // On a phone that section is far down the room screen: brought into view once the screen is drawn (at most 5 s).
    const until = Date.now() + 5000, look = () => {
     const fold = shadow.querySelector?.('[data-page="rooms"] .ot-fold[data-fold="notifications"]');
     if (fold) fold.scrollIntoView({block: 'start'}); else if (Date.now() < until) requestAnimationFrame(look);
    };
    requestAnimationFrame(look);
   }});
  }) : [kit.empty({icon: 'thermostat', text: t('The Hub has not reported any rooms yet.')})]));
 });
 return h('div', {class: 'nn-page', 'data-screen': 'house'},
  kit.card({title: t('The house'), icon: 'home', cls: 'nn-card', data: {block: 'house'}}, toggle, groups),
  kit.card({title: t('Rooms'), icon: 'thermostat', summary: t('A room\'s messages, and who gets them, are set on its own screen.'), cls: 'nn-card', data: {block: 'rooms'}}, rows));
}

(window.OpenThermostatSettingsSections ||= []).push(['notifications', {
 title: (model, item) => (item === 'people' ? 'Who gets messages' : item === 'house' ? 'Which messages' : 'Notifications'),
 subtitle: (model, item) => (item == null ? 'By default only the message about boiler faults and Hub stops is on. You switch on the rest yourself.'
  : item === 'people' ? 'Each person\'s phone, and whether they also get the messages about the house.'
   : item === 'house' ? 'Messages about the house and about each room.' : 'The phone or app that gets this person\'s messages.'),
 parent: item => (String(item).startsWith(person_) ? {route: '#notifications/people', label: 'Who gets messages'} : null),
 texts: TEXTS,
 errors: ERRORS,
 cards: true,
 skeleton: 'rows',
 values,
 // Only what differs from the screen as shown; No phone is sent as null. A preselected suggestion counts as a change.
 // The save bar over a preselected suggestion you did not touch: what stands unsaved is our proposal, not your change.
 dirtyText: (v, m) => ('person' in m && m.phone == null && m.suggested?.service && v.phone === m.suggested.service
  && v.house_too === (m.house_too === true) ? 'Suggested phone not saved yet' : null),
 toSave: (v, m) => {
  const shown = values(m), out = Object.fromEntries(Object.entries(v).filter(([k, x]) => !same(x, shown[k])));
  if (out.phone === none) out.phone = null;
  return out;
 },
 // "Changed by you; elsewhere it is now …" in this screen's words.
 shown: (key, value, t) => (Array.isArray(value) ? value.map(k => (KINDS[k] ? t(KINDS[k]) : k)).join(', ')
  : key === 'phone' ? (value === none ? t('No phone') : `notify.${value}`) : undefined),
 render: ctx => {
  const {item} = ctx;
  const el = item == null ? overview(ctx) : item === 'people' ? people(ctx) : item === 'house' ? house(ctx) : person(ctx);
  el.append(ctx.kit.h('style', {text: CSS}));
  return el;
 }
}]);
