/* The settings panel of the OpenThermostat dashboard: the tab "Settings" / "Instellingen" (1.4; 1.4.1 phase 2; 1.4.2).
   One web component that knows only `hass` and its route (after #: #overview, #<section>, #<section>/<item>, #room/<id>;
   pushState and popstate); backend settings.py. This core is the only module every Home Assistant page loads; when the
   tab opens it loads the component kit (emthera-settings-kit.js, window.OpenThermostatSettingsKit) and the section
   modules from the overview's `modules` list. The core draws the overview (seven entries; on a wide screen the
   installation at a glance beside them), the frame, the save bar, the read-only sentence, the "changed elsewhere" banner
   and the pages that say why a section cannot open: the E32 is not connected (the one way to Configure), a section
   module did not load, or Home Assistant runs a newer OpenThermostat than this page (then no module loads; every
   screen asks you to reload). A section draws its screens with the kit; spec.dirtyText(values, model) may word the
   save bar's "You changed something."; spec.unsaved(model) true: the page may be saved as it stands (Save without a
   change, the bar saying nothing of a change, Undo with nothing to undo). Texts: TEXTS, English key, Dutch values
   (test/ha-settings-texts.test.cjs). How to build a section: HA-INSTELPANEEL-ONTWERP.nl.md chapter 10 and
   HA-INSTELPANEEL-FASE2.nl.md chapter 4. */
// The overview's seven entries: [route, title, icon].
const ENTRIES = [['rooms', 'Rooms', 'thermostat'], ['house', 'House', 'home'], ['heating', 'Heating and boiler', 'fire'], ['devices', 'Devices', 'devices'],
 ['notifications', 'Notifications', 'bell'], ['energy', 'Energy and outside temperature', 'flash'], ['installation', 'Installation', 'wrench']];
const TITLES = {rooms: 'Rooms', house: 'House', heating: 'Heating and boiler', devices: 'Devices', notifications: 'Notifications',
 energy: 'Energy and outside temperature', installation: 'Installation'};
// Routes of earlier versions and where they lead now (1.4's Dashboard and name and Advanced are Installation's).
const MOVED = {general: () => '#installation', advanced: item => '#installation' + (item ? '/' + encodeURIComponent(item) : '')};
const WIDE = 960;
const CONFIGURE = '/config/integrations/integration/emthera';
const TEXTS = {
 nl: {
  'Settings': 'Instellingen',
  'Rooms': 'Ruimtes', 'House': 'Huis', 'Heating and boiler': 'Verwarming en ketel', 'Devices': 'Apparaten', 'Notifications': 'Meldingen',
  'Energy and outside temperature': 'Energie en buitentemperatuur', 'Installation': 'Installatie',
  'Only an administrator of Home Assistant can change this.': 'Alleen een beheerder van Home Assistant kan dit wijzigen.',
  'Loading…': 'Laden…', 'Saving…': 'Opslaan…', 'Saved.': 'Opgeslagen.', 'You changed something.': 'Je hebt iets gewijzigd.',
  'Save': 'Opslaan', 'Undo': 'Ongedaan maken', 'Not saved': 'Niet opgeslagen',
  'Back to {page}': 'Terug naar {page}',
  'Connect the Hub first: Configure → Hub connection.': 'Verbind eerst de Hub: Configureren → Hub-verbinding.',
  'Open Configure': 'Configureren openen',
  'Changed elsewhere': 'Elders gewijzigd',
  'These settings were changed elsewhere while you were editing. What you changed is kept and marked; the rest now shows what is saved. Save again to keep your changes.': 'Deze instellingen zijn intussen elders gewijzigd. Wat jij wijzigde blijft staan en is gemarkeerd; de rest toont nu wat er is opgeslagen. Sla opnieuw op om je wijzigingen te bewaren.',
  'Changed by you': 'Door jou gewijzigd',
  'Changed by you; elsewhere it is now {value}.': 'Door jou gewijzigd; elders is het nu {value}.',
  'On': 'Aan', 'Off': 'Uit', 'Heat along only': 'Alleen meeverwarmen',
  'The Hub cannot be reached. Check the connection and try again.': 'De Hub is niet bereikbaar. Controleer de verbinding en probeer het opnieuw.',
  'The Hub has no password of its own.\nPress the button with the gear briefly. Then choose a password on the Hub first.': 'De Hub heeft geen eigen wachtwoord.\nDruk kort op de knop met het tandwiel. Kies daarna eerst een wachtwoord op de Hub.',
  'The change could not be confirmed. Reload the page to see what is saved.': 'De wijziging kon niet worden bevestigd. Laad de pagina opnieuw om te zien wat er is opgeslagen.',
  'This installation is not available. Look under Settings → Devices & services → Emthera.': 'Deze installatie is niet beschikbaar. Kijk bij Instellingen → Apparaten en diensten → Emthera.',
  'This page does not match the installed Emthera. Reload the page.': 'Deze pagina past niet bij de geïnstalleerde Emthera. Laad de pagina opnieuw.',
  'The settings were changed elsewhere. Reload the page and try again.': 'De instellingen zijn elders gewijzigd. Laad de pagina opnieuw en probeer het opnieuw.',
  'This version of Home Assistant cannot store this change. Update Home Assistant and try again.': 'Deze versie van Home Assistant kan deze wijziging niet bewaren. Werk Home Assistant bij en probeer het opnieuw.',
  'This value cannot be saved. Check the fields and try again.': 'Deze waarde kan niet worden opgeslagen. Controleer de velden en probeer het opnieuw.',
  'The change was not saved. Try again.': 'De wijziging is niet opgeslagen. Probeer het opnieuw.',
  'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.': 'De Hub heeft geen vrije websessie: sluit Hub-pagina\'s die je niet gebruikt, of wacht twee minuten, en probeer het opnieuw.',
  'The Hub is updating or restarting. Try again once its web page opens normally.': 'De Hub wordt bijgewerkt of start opnieuw. Probeer het opnieuw zodra zijn webpagina normaal opent.',
  'These settings could not be read. Reload the page.': 'Deze instellingen konden niet worden gelezen. Laad de pagina opnieuw.',
  'Emthera was updated. Reload the page to use the new version.': 'Emthera is bijgewerkt. Laad de pagina opnieuw om de nieuwe versie te gebruiken.',
  'The settings could not be loaded. Reload the page.': 'De instellingen konden niet worden geladen. Laad de pagina opnieuw.',
  'Reload': 'Opnieuw laden',
  'At a glance': 'In één oogopslag', 'Boiler': 'Ketel', 'Smart warm-up': 'Slim opwarmen', 'Weather compensation': 'Weerafhankelijke regeling',
  'Holiday until {until}': 'Vakantie tot {until}', 'Next holiday: {from} – {until}': 'Volgende vakantie: {from} – {until}',
  'No holiday planned': 'Geen vakantie gepland', 'No rooms yet': 'Nog geen ruimtes',
  // Rare refusals of a room-plan write that no section words itself (R142-HA-PANEL §1).
  'The Hub did not accept these water temperature limits. Older Hub software accepts at most 60 °C; update the Hub to use a higher maximum.': 'De Hub accepteert deze grenzen van de watertemperatuur niet. Oudere Hub-software accepteert hoogstens 60 °C; werk de Hub bij om een hoger maximum te gebruiken.',
  'The week program of this room could not be read. Save it again under Week program, then save here.': 'Het weekprogramma van deze ruimte kon niet gelezen worden. Sla het opnieuw op bij Weekprogramma en sla daarna hier op.',
  'A day of the week program has more than 6 switch times. Remove some under Week program, then save again.': 'Een dag van het weekprogramma heeft meer dan 6 schakeltijden. Verwijder er een paar bij Weekprogramma en sla daarna opnieuw op.',
  'The Hub has no storage space left for the room plan. Remove a room you no longer use, or a few switch times from the week programs, and save again. Nothing was saved.': 'De Hub heeft geen opslagruimte meer voor het ruimteplan. Verwijder een ruimte die je niet meer gebruikt, of een paar schakeltijden uit de weekprogramma\'s, en sla opnieuw op. Er is niets opgeslagen.',
  'You set the room with a device, or the Hub drives it as a valve. Choose one of the two.': 'Met een apparaat stel je de ruimte in, of de Hub stuurt het als kraan aan. Kies een van de twee.',
  'This room is no longer on the Hub.': 'Deze ruimte staat niet meer op de Hub.',
  'These settings could not be read from the Hub.': 'Deze instellingen konden niet van de Hub worden gelezen.',
  'Try again': 'Opnieuw proberen'}};
// The sentence of each error code the backend sends (settings.py); a section adds its own (spec.errors).
const ERRORS = {
 e32_unreachable: 'The Hub cannot be reached. Check the connection and try again.',
 e32_no_own_password: 'The Hub has no password of its own.\nPress the button with the gear briefly. Then choose a password on the Hub first.',
 e32_settings_no_free_session: 'The Hub has no free web session: close Hub pages you do not use, or wait two minutes, then try again.',
 e32_settings_busy: 'The Hub is updating or restarting. Try again once its web page opens normally.',
 save_uncertain: 'The change could not be confirmed. Reload the page to see what is saved.',
 setup_save_uncertain: 'The change could not be confirmed. Reload the page to see what is saved.',
 unavailable: 'This installation is not available. Look under Settings → Devices & services → Emthera.',
 unknown_section: 'This page does not match the installed Emthera. Reload the page.',
 unknown_action: 'This page does not match the installed Emthera. Reload the page.',
 unknown_command: 'This page does not match the installed Emthera. Reload the page.',
 not_admin: 'Only an administrator of Home Assistant can change this.',
 unauthorized: 'Only an administrator of Home Assistant can change this.',
 setup_changed: 'The settings were changed elsewhere. Reload the page and try again.',
 setup_platform_unsupported: 'This version of Home Assistant cannot store this change. Update Home Assistant and try again.',
 setup_invalid: 'This value cannot be saved. Check the fields and try again.',
 e32_rejected_flow_limits: 'The Hub did not accept these water temperature limits. Older Hub software accepts at most 60 °C; update the Hub to use a higher maximum.',
 e32_program_invalid: 'The week program of this room could not be read. Save it again under Week program, then save here.',
 e32_program_too_many: 'A day of the week program has more than 6 switch times. Remove some under Week program, then save again.',
 e32_storage_full: 'The Hub has no storage space left for the room plan. Remove a room you no longer use, or a few switch times from the week programs, and save again. Nothing was saved.',
 // One role per valve (CONTRACT-1.4.2 §2, HA-SETDEV): the room screen's save and Configure's room step refuse it.
 device_two_roles: 'You set the room with a device, or the Hub drives it as a valve. Choose one of the two.',
 // A room another screen names (Notifications → a room) that the E32 no longer has.
 e32_room_missing: 'This room is no longer on the Hub.'};
// 1.4.10: a read that fails when a section opens, with one of these codes ("the Hub did not answer", the catch-all of the
// backend), is tried again by the panel itself, READ_RETRIES more times after READ_PAUSE_MS, before an error is shown. Never
// a save. A refusal a retry cannot cure (password, update, no free session) is shown at once, as before.
const READ_RETRY_CODES = new Set(['e32_unreachable', 'e32_settings_unreachable']);
const READ_RETRIES = 2, READ_PAUSE_MS = 1200;
const STATES = {active: ['On', 'heat', 'fire'], follow: ['Heat along only', 'along', 'thermometer'], inactive: ['Off', 'rest', 'close']};
// What the boiler does (the boiler activity sensor), in the Boiler now card's words: the sensor's own state words through
// Home Assistant ("Resting" for idle, as the card's band); this table [en, nl] only when Home Assistant has none. A state
// without a word here (unknown, unavailable, a newer one) shows nothing: never a raw state.
const ACTIVITY = {idle: ['Resting', 'In rust'], heating: ['Heating', 'Verwarmen'], tapping: ['Tapping', 'Tappen'],
 keep_warm: ['Keeping warm', 'Warmhouden'], charging: ['Charging the tank', 'Vat opwarmen'],
 hot_water: ['Hot water', 'Warm water']};
const activityWord = (hass, st, lang) => {
 const own = st && Object.hasOwn(ACTIVITY, st.state) ? ACTIVITY[st.state] : null;
 if (!own) return '';
 let text = '';
 try {
  if (st.state !== 'idle') text = hass.formatEntityState?.(st) || '';
  if (!text || text === st.state) text = hass.localize?.('component.emthera.entity.sensor.boiler_activity.'
   + (st.state === 'idle' ? 'state_attributes.card.state.resting' : 'state.' + st.state)) || '';
 } catch (e) { text = ''; }
 return typeof text === 'string' && text && text !== st.state ? text : own[lang === 'nl' ? 1 : 0];
};

/* ---- loading the kit and the sections ---------------------------------------------------------------------------- */
const SELF = (() => { try { return new URL(import.meta.url).pathname; } catch (e) { return ''; } })();
let KIT = null;
const hosts = new Set(), imports = new Map();
const load = url => {
 if (!imports.has(url)) imports.set(url, import(url).then(() => true, err => { console.error('Emthera settings module', url, err); imports.delete(url); return false; }));
 return imports.get(url);
};
// The kit at the panel's own version (the overview names it too); the core's words join it. A kit address that failed
// is not tried again (after a Home Assistant update the guessed one answers 404): the page says to reload instead.
let kitReady = null;
const kitFailed = new Set();
const adopt = kit => {
 if (KIT) return;
 KIT = kit; kit.addTexts(TEXTS);
 kit.onSection(name => { for (const host of hosts) host._sectionDefined(name); });
};
const kitFrom = url => {
 if (KIT) return Promise.resolve(KIT);
 if (kitFailed.has(url)) return Promise.resolve(null);
 kitReady = load(url).then(() => {
  const kit = window.OpenThermostatSettingsKit;
  if (kit?.version >= 2) adopt(kit);
  else { kitFailed.add(url); kitReady = null; }
  for (const host of hosts) host._start();
  return KIT;
 });
 return kitReady;
};
const KIT_GUESS = SELF.startsWith('/emthera/emthera-settings-') ? SELF.replace('/emthera-settings-', '/emthera-settings-kit-') : '';
const fill = (text, values = {}) => String(text).replace(/\{(\w+)\}/g, (all, k) => (k in values ? values[k] : all));
const langOf = hass => {
 const l = String(hass?.locale?.language || hass?.language || 'en').slice(0, 2).toLowerCase();
 return l === 'nl' ? 'nl' : 'en';
};
const say = (lang, key, values) => (KIT ? KIT.translate(lang, key, values) : fill((lang !== 'en' && TEXTS[lang]?.[key]) || key, values));
const clone = v => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
// Each part of an item on its own (#devices/sensor/a4c1…, not sensor%2Fa4c1…); the kit's parseRoute reads both.
const routeOf = (section, item) => '#' + (section ? section + (item ? '/' + String(item).split('/').map(encodeURIComponent).join('/') : '') : 'overview');
// Home Assistant runs another OpenThermostat than the one this page loaded (an update without a reload).
const staleOf = overview => !!(overview?.module_url && SELF && SELF.startsWith('/emthera/') && overview.module_url !== SELF);
const reload = () => location.reload();
// A websocket error ({code, translation_placeholders}); anything else is a fault of the page itself: logged, said plainly.
const errorOf = err => {
 const code = err && (err.code || err.error?.code);
 if (!code) console.error('Emthera settings', err);
 return {code: code || 'unknown', data: err?.translation_placeholders || err?.error?.translation_placeholders || {}};
};
const numberOf = v => (typeof v === 'number' && Number.isFinite(v) ? v : typeof v === 'string' && v.trim() !== '' && Number.isFinite(Number(v)) ? Number(v) : null);

/* ---- the panel ------------------------------------------------------------------------------------------------ */
class OpenThermostatSettings extends HTMLElement {
 constructor() {
  super();
  this.attachShadow({mode: 'open'});
  this._route = this._parse(location.hash);
  this._drafts = new Map();  // section/item -> {values, original, token}: a draft kept while you look elsewhere
  this._overview = null; this._overviewError = null; this._page = null; this._wide = false; this._generation = 0;
  this._onPop = () => this._go(location.hash, false);
  this._onUnload = e => { if (this._page?.guard?.()) { e.preventDefault(); e.returnValue = ''; } };
 }
 setConfig(config) {
  if (!config || typeof config.entry_id !== 'string' || !config.entry_id)
   throw new Error('This card needs the entry_id of an Emthera installation; the Emthera dashboard adds it for you.');
  this._config = {...config};
  if (this._hass) this._start();
 }
 set hass(hass) {
  const before = this._hass;
  this._hass = hass;
  // Light or dark (CONTRACT-1.4.1 §8): Home Assistant's theme, else the system's; the kit's dark values follow the host.
  const dark = typeof hass?.themes?.darkMode === 'boolean' ? hass.themes.darkMode : !!window.matchMedia?.('(prefers-color-scheme: dark)').matches;
  if (this.dataset.theme !== (dark ? 'dark' : 'light')) this.dataset.theme = dark ? 'dark' : 'light';
  const key = [langOf(hass), hass?.user?.is_admin];
  if (!before || !same(key, this._key)) { this._key = key; if (this._config) this._start(); return; }
  this._live();
 }
 get hass() { return this._hass; }
 getCardSize() { return 12; }
 getGridOptions() { return {columns: 'full'}; }
 connectedCallback() {
  hosts.add(this);
  window.addEventListener('popstate', this._onPop);
  window.addEventListener('beforeunload', this._onUnload);
  if (typeof ResizeObserver === 'function') {
   this._resize = new ResizeObserver(entries => this._measure(entries[0]?.contentRect?.width));
   this._resize.observe(this);
  }
  this._route = this._parse(location.hash);
  if (this._hass && this._config) this._start();
 }
 disconnectedCallback() {
  hosts.delete(this);
  window.removeEventListener('popstate', this._onPop);
  window.removeEventListener('beforeunload', this._onUnload);
  this._resize?.disconnect();
  clearTimeout(this._savedTimer);
 }
 get lang() { return langOf(this._hass); }
 t(key, values) { return say(this.lang, key, values); }
 get admin() { return this._hass?.user?.is_admin !== false && this._overview?.admin !== false; }
 // The route (an address of an earlier version, MOVED, is replaced when its page opens).
 _parse(hash) {
  let route = {section: null, item: null};
  if (KIT) route = KIT.parseRoute(hash);
  else {
   const [head, ...rest] = String(hash || '').replace(/^#/, '').split('/');
   if (head && head !== 'overview' && /^[a-z_]+$/.test(head)) route = {section: head === 'room' ? 'rooms' : head, item: rest.join('/') || null};
  }
  return route;
 }
 _measure(width) {
  const wide = (width ?? this.getBoundingClientRect().width) >= WIDE;
  if (wide === this._wide) return;
  this._wide = wide;
  this.shadowRoot.querySelector('.shell')?.classList.toggle('wide', wide);
  if (KIT) { this._renderList(); this._renderPage(); }  // one column shows the list or the page; the back link differs
 }
 _start() {
  if (!this.isConnected || !this._hass || !this._config) return;
  if (!KIT) {
   this._boot();
   if (!this._overview && !this._booting) { this._booting = true; this._loadOverview(); }
   if (!kitReady && KIT_GUESS && !this._stale) kitFrom(KIT_GUESS);
   return;
  }
  this._route = this._parse(location.hash);
  this._keepDraft();
  this._measure();
  this._renderShell();
  if (!this._overview && !this._booting) this._loadOverview();
  this._booting = false;
  this._openPage();
 }
 // Before the kit arrives: quiet placeholders in the shape of the overview, or what to do (reload) with a button.
 _boot() {
  const box = document.createElement('div');
  box.className = 'boot'; box.setAttribute('role', 'status'); box.setAttribute('aria-label', this.t('Loading…'));
  const say = this._stale ? 'Emthera was updated. Reload the page to use the new version.'
   : (this._overviewError || this._overview) && !kitReady && kitFailed.size ? 'The settings could not be loaded. Reload the page.'
    : this._overviewError && !kitReady ? 'The settings could not be loaded. Reload the page.' : null;
  if (say) {
   const button = Object.assign(document.createElement('button'), {type: 'button', className: 'boot-reload', textContent: this.t('Reload')});
   button.dataset.reload = ''; button.addEventListener('click', reload);
   box.append(Object.assign(document.createElement('p'), {textContent: this.t(say)}), button);
  } else box.innerHTML = '<p class="boot-title"></p>' + '<div class="boot-bone"></div>'.repeat(4);
  const style = document.createElement('style'); style.textContent = BOOT;
  this.shadowRoot.replaceChildren(style, box);
 }
 _sectionDefined(name) {
  const p = this._page;
  if (p && p.section === name && ['unloaded', 'waiting'].includes(p.status) && !this._stale) this._openPage();
 }
 // Navigation inside the panel: a route (#general) pushed on the history, or (popstate) the one the browser went to.
 async _go(hash, push = true) {
  const route = this._parse(hash);
  // A popstate to where the panel already is (Home Assistant closing a dialog it opened): nothing to do.
  if (!push && route.section === this._route.section && route.item === this._route.item) return;
  // A section that holds unsaved work of its own (the week planner) asks first.
  const question = this._page?.guard?.();
  if (question && KIT) {
   if (!push) { try { history.pushState({openthermostat_settings: true}, '', routeOf(this._route.section, this._route.item)); } catch (e) { /* no history */ } }
   if (!(await KIT.confirm(this.shadowRoot, {...question, lang: this.lang}))) return;
   push = true;
  }
  this._keepDraft();
  this._said = null;   // what a save said stays until the user moves on
  if (push) { try { history.pushState({openthermostat_settings: true}, '', routeOf(route.section, route.item)); } catch (e) { /* no history here */ } }
  this._route = route;
  this._renderList();
  this._openPage();
  if (route.section == null) this._loadOverview();
  if (!this._wide && this.getBoundingClientRect().top < 0) this.scrollIntoView({block: 'start'});
 }
 // Navigation elsewhere in Home Assistant (Configure): its path and location-changed.
 _navigate(path) {
  try { history.pushState(null, '', path); } catch (e) { return; }
  window.dispatchEvent(new CustomEvent('location-changed', {detail: {replace: false}}));
 }
 _ws(msg) { return this._hass.callWS({entry_id: this._config.entry_id, ...msg}); }
 async _loadOverview() {
  const generation = ++this._generation;
  try {
   const result = await this._ws({type: 'emthera/settings/overview', language: this.lang});
   if (generation !== this._generation) return;
   this._overview = result; this._overviewError = null;
   // A newer OpenThermostat in Home Assistant than this page: no module of it is loaded into this older core (P3).
   if (staleOf(result)) { this._stale = true; this._settled = true; }
   else this._loadModules(result.modules);
  } catch (err) {
   if (generation !== this._generation) return;
   this._overviewError = errorOf(err).code;
   this._settled = true;
   if (!KIT) { if (!kitReady) this._boot(); return; }
  }
  if (!KIT) { if (this._stale || !kitReady) this._boot(); return; }
  this._renderList();
  if (!this._page) this._renderPage();
  if (['fallback', 'unloaded', 'waiting'].includes(this._page?.status) || (this._stale && this._page && this._page.status !== 'stale')) this._openPage();
 }
 // The kit first (when the guess from this module's own address did not bring it), then every section in parallel.
 _loadModules(list = []) {
  const kit = list.find(m => m?.name === 'kit');
  if (!KIT && kit?.url && (kit.url !== KIT_GUESS || (!kitReady && !kitFailed.has(kit.url)))) kitFrom(kit.url);
  const all = list.filter(m => m?.name !== 'kit' && typeof m?.url === 'string').map(m => load(m.url));
  Promise.allSettled(all).then(() => { this._settled = true; if (KIT && this._page?.status === 'waiting') this._openPage(); });
 }
 _keepDraft() {
  const p = this._page;
  if (p?.status === 'ready' && this._dirty()) this._drafts.set(p.key, {values: clone(p.values), original: clone(p.original), token: p.token});
 }
 // A page's status: loading, ready, error; waiting (its module is still on its way); fallback (the E32 is not
 // connected: the one way to Configure); unloaded (its module did not load, or the backend has no editor for it);
 // stale (Home Assistant runs a newer OpenThermostat: reload).
 async _openPage() {
  const {section, item} = this._route;
  clearTimeout(this._savedTimer);
  if (!section) { this._page = null; this._renderPage(); this._renderList(); return; }
  const key = section + '/' + (item ?? ''), spec = KIT.sections.get(section);
  const info = this._overview?.sections?.find(s => s.name === section);
  // An address of an earlier version, or a screen a section moved elsewhere (the House's contacts are on the room
  // screen now), goes where it is now.
  const moved = MOVED[section]?.(item) || spec?.redirect?.(item);
  if (moved) { try { history.replaceState(history.state, '', moved); } catch (e) { /* no history */ } this._route = this._parse(moved); this._openPage(); return; }
  const status = this._stale ? 'stale' : info && !info.available ? 'fallback' : !spec && !this._settled ? 'waiting'
   : !spec || (info && !info.editable) ? 'unloaded' : null;
  if (status) { this._page = {key, section, item, status}; this._renderPage(); this._renderList(); return; }
  const page = this._page = {key, section, item, spec, status: 'loading', errors: {}, conflicts: new Set()};
  this._renderPage(); this._renderList();
  for (let attempt = 0; ; attempt++) {
   try {
    const result = await this._ws({type: 'emthera/settings/get', section, item});
    if (this._page !== page) return;
    this._ready(page, result, this._drafts.get(key));
    this._drafts.delete(key);
    break;
   } catch (err) {
    if (this._page !== page) return;
    const {code, data} = errorOf(err);
    if (READ_RETRY_CODES.has(code) && attempt < READ_RETRIES) {   // the loading state stays; the next try follows after a pause
     await new Promise(done => setTimeout(done, this._readPause ?? READ_PAUSE_MS));
     if (this._page !== page) return;
     continue;
    }
    page.status = 'error'; page.baseError = code; page.basePlaceholders = data.placeholders;
    page.readFailed = READ_RETRY_CODES.has(code);   // its own sentence and the Try again button (not the save's sentence)
    break;
   }
  }
  this._renderPage(); this._renderList();
 }
 // A model came in: the values to edit, with a kept draft laid over it (its changes marked; a conflict when the
 // value elsewhere moved too).
 _ready(page, {model, token}, draft) {
  const values = page.spec.values ? page.spec.values(clone(model)) : clone(model);
  page.status = 'ready'; page.model = model; page.token = token; page.original = clone(values); page.values = clone(values);
  page.conflicts = new Set(); page.banner = false;
  if (draft) this._merge(page, draft);
 }
 _merge(page, draft) {
  for (const k of Object.keys(draft.values)) {
   // Not changed by you, or what you changed is what is saved now: the fresh value stays.
   if (same(draft.values[k], draft.original[k]) || same(draft.values[k], page.original[k])) continue;
   page.values[k] = clone(draft.values[k]);
   if (draft.token !== page.token && !same(page.original[k], draft.original[k])) page.conflicts.add(k);
  }
  page.banner = draft.token !== page.token && this._dirty(page);
 }
 _dirty(p = this._page) { return !!p && p.status === 'ready' && !same(p.values, p.original); }
 // spec.unsaved(model): what stands is not yet saved though nothing was changed (an old answer of the Hub that only a save replaces).
 _unsaved(p = this._page) { try { return !!p && p.status === 'ready' && !!p.spec?.unsaved?.(p.model); } catch (e) { return false; } }
 _changed(key) {
  const p = this._page;
  if (!p || p.status !== 'ready') return;
  if (p.errors[key]) { delete p.errors[key]; p.fields?.[key]?.setError(''); }
  this._markField(key);
  this._renderBar();
  if (this._dirty() !== !!this._listDirty) this._renderList();  // the list's "Not saved" follows
 }
 _markField(key) {
  const p = this._page, f = p.fields?.[key];
  if (!f) return;
  const mine = !same(p.values[key], p.original[key]);
  if (mine && p.conflicts.has(key)) f.setMark('conflict', this.t('Changed by you; elsewhere it is now {value}.', {value: p.spec.shown?.(key, p.original[key], (k, v) => this.t(k, v)) ?? this._shown(p.original[key])}));
  else f.setMark(mine ? 'changed' : null, mine ? this.t('Changed by you') : '');
 }
 _shown(v) {
  if (v === true) return this.t('On');
  if (v === false) return this.t('Off');
  if (Array.isArray(v)) return v.join(', ');
  return typeof v === 'number' ? KIT.number(v, this._hass, 2) : String(v ?? '');
 }
 _undo() {
  const p = this._page;
  if (!p || p.status !== 'ready') return;
  p.values = clone(p.original); p.errors = {}; p.baseError = null; p.conflicts = new Set(); p.banner = false;
  this._renderPage(); this._renderList();
 }
 // Save the page's fields; or (act) an action's own values at once, after its question; your unsaved fields stay.
 // 1.4.13 (ronde 8, S2): the Hub refuses a save that would remove a circuit nobody named, with what would go: one question from
 // that (spec.wouldGo); "Yes" sends the same save again naming them with the refusal's version (``again``, what it adds: never a
 // second question). The slot of ronde 8 (V2): what a save removed is said after it, where the user is then (``done``, the question's
 // done, or spec.done for a page's own save), until he moves on (V9: "No" to the question is said the same way, as a plain notice).
 async _save(act, question, again, done) {
  const p = this._page;
  if (!p || p.status !== 'ready' || p.saving || p.reload || !(act || this._dirty() || this._unsaved()) || !this.admin) return false;
  if (!act && !again) question = p.spec.confirm?.(clone(p.values), p.model, this._ctx(p));
  if (question) {
   const yes = await KIT.confirm(this.shadowRoot, {...question, lang: this.lang});
   // 1.4.14 (D): a question whose two answers both save (question.pick: the values each answer sets), like the Hub's "To 60 °C" / "Leave it"
   if (!yes && !question.pick) return false;
   if (this._page !== p) return false;
   if (question.pick) p.values = {...p.values, ...question.pick[yes ? 'yes' : 'no']};
  }
  if (this._page !== p) return false;
  const draft = act && this._dirty() ? {values: clone(p.values), original: clone(p.original), token: p.token} : null;
  p.saving = true; p.baseError = null; this._said = null; this._renderBar();
  try {
   const sent = act || (p.spec.toSave ? p.spec.toSave(clone(p.values), p.model) : clone(p.values)), values = again ? {...sent, ...again} : sent;
   const before = p.model;
   const result = await this._ws({type: 'emthera/settings/save', section: p.section, item: p.item, token: p.token, values});
   if (this._page !== p) return true;
   this._ready(p, result, draft);
   const said = done || question?.done || ((!act || p.spec.doneActs) && p.spec.done?.(values, before, (k, v) => this.t(k, v), result.model)) || null;
   // spec.saved: a route after the save (a new room's own page).
   const next = p.spec.saved?.(result.model, p.item);
   if (said?.length) { const to = next ? this._parse(next) : p; this._said = {key: to.section + '/' + (to.item ?? ''), text: said, tone: 'success'}; }
   if (next) { try { history.replaceState(history.state, '', next); } catch (e) {} this._route = this._parse(next); this._renderList(); this._openPage(); this._loadOverview(); return true; }
   p.banner = false; p.saving = false; p.saved = true;
   this._savedTimer = setTimeout(() => { if (this._page === p) { p.saved = false; this._renderBar(); } }, 4000);
   this._renderPage();
   this._loadOverview();
   return true;
  } catch (err) {
   if (this._page !== p) return false;
   p.saving = false;
   let {code, data} = errorOf(err);
   if (code === 'changed_elsewhere' && data.model && data.token) {
    const mine = {values: clone(p.values), original: clone(p.original), token: p.token};
    this._ready(p, {model: data.model, token: data.token}, mine);
    p.banner = true;
   } else if (code === 'changed_elsewhere') {
    this._keepDraft(); this._openPage(); return false;
   } else {
    // A refusal after a part of the save was stored (settings.py): the screen as it is now, your other changes kept.
    // 1.4.13 (ronde 4, V11): a refusal after the save stored a new item (a new room whose second step failed) names that item: the
    // page becomes that item's, so the next save changes it and never makes a second one.
    if (typeof data.item === 'string' && data.item && data.item !== p.item) {
     p.spec.moved?.(p.item, data.item);   // ronde 8 (S6): what was open on the screen stays open on the stored item
     p.item = data.item; this._route = {section: p.section, item: data.item};
     try { history.replaceState(history.state, '', routeOf(p.section, data.item)); } catch (e) { /* no history */ }
     this._renderList();
    }
    if (code === 'saved_reread') { this._openPage(); return false; }   // S6: stored, then not read: read again, never "nothing saved"
    if (data.model && data.token) this._ready(p, {model: data.model, token: data.token}, {values: clone(p.values), original: clone(p.original), token: data.token});
    const ask = !again && data.would_go && p.spec.wouldGo?.(data.would_go, code, (k, v) => this.t(k, v));
    if (ask) {
     this._renderPage();
     const yes = await KIT.confirm(this.shadowRoot, {...ask, lang: this.lang});
     if (this._page !== p) return false;
     // "Yes": the same save (a page's from the screen as it is now: a room stored meanwhile is not stored twice), naming them
     if (yes) return this._save(act, null, {manifolds_gone: {version: data.would_go.version, ids: data.would_go.manifolds.map(m => m.id)}}, ask.done);
     // "No": nothing more is saved; what was typed stays; said as a plain notice (the slot, V9), not as an error
     this._said = {key: p.key, text: [this._error(ask.no)], tone: 'info'};
     this._renderPage();
     return false;
    }
    if (data.field && data.field !== 'base' && p.fields?.[data.field]) p.errors[data.field] = this._error(code, data.placeholders);
    else { p.baseError = code; p.basePlaceholders = data.placeholders; p.reload = this._saysReload(code); }
   }
   this._renderPage();
   const first = Object.keys(p.errors)[0];
   if (first) p.fields?.[first]?.focus();
   return false;
  }
 }
 // 1.4.13 (V16): a refusal whose sentence says to reload the page; the page then has the button for it and no Save until read again.
 _saysReload(code, spec = this._page?.spec) { return String(spec?.errors?.[code] || ERRORS[code] || '').includes('Reload the page'); }
 // "Reload" beside such a refusal: the page read again from the backend, what was typed on it gone (as a reload of the page).
 _reread() { const p = this._page; if (!p) return; this._drafts.delete(p.key); this._said = null; this._openPage(); }
 _error(code, placeholders = {}, spec = this._page?.spec) {
  const sentence = spec?.errors?.[code] || ERRORS[code];
  return sentence ? this.t(sentence, placeholders || {}) : this.t('The change was not saved. Try again.');
 }
 // An action of the section (CONTRACT-1.4.1 §3): a Promise of its answer, or it throws {code, field, placeholders, text}.
 async _action(p, name, values) {
  try {
   return await this._ws({type: 'emthera/settings/action', section: p.section, ...(p.item != null ? {item: p.item} : {}), action: name,
    ...(values !== undefined ? {values} : {})});
  } catch (err) {
   const {code, data} = errorOf(err);
   throw {code, field: data.field || 'base', placeholders: data.placeholders || {}, text: this._error(code, data.placeholders, p.spec)};
  }
 }
 // What a section's render gets: the model, the values it edits and the kit bound to this page.
 _ctx(p) {
  const self = this, readOnly = !this.admin;
  const settings = this._config.settings_path || '';
  return {
   hass: this._hass, lang: this.lang, admin: !readOnly, readOnly, model: p.model, values: p.values, item: p.item, section: p.section,
   entry_id: this._config.entry_id, overview: this._overview, wide: this._wide,
   kit: KIT, t: (k, v) => this.t(k, v),
   paths: {settings, configure: this._overview?.configure_path || CONFIGURE},
   navigate: hash => this._go(hash), open: path => this._navigate(path),
   // Read this screen again (1.4.2), without a history entry; your unsaved changes stay as a draft over the fresh model.
   reload: () => { if (self._page !== p) return; self._keepDraft(); self._openPage(); },
   // A field bound to values[key]: its edits mark it and show the save bar; disabled for a non-administrator.
   field(kind, key, o = {}) {
    const f = (typeof kind === 'function' ? kind : KIT.fields[kind])({...o, key, hass: self._hass, value: p.values[key], disabled: readOnly || o.disabled,
     onChange: v => { p.values[key] = v; o.onChange?.(v); self._changed(key); }});
    (p.fields ||= {})[key] = f;
    if (p.errors[key]) f.setError(p.errors[key]);
    queueMicrotask(() => self._markField(key));
    return f.el;
   },
   row: o => KIT.row({...o, route: o.route, onClick: o.route ? e => { e.preventDefault(); self._go(o.route); } : o.onClick}),
   // An action that saves (Remove, Back to automatic): its own values at once after the question; resolves true once saved.
   act: (values, question) => self._save(clone(values), question),
   // An operation that is not a save (a scan, a probe, a restore step): settings/action.
   action: (name, values) => self._action(p, name, values),
   // A section's own unsaved work (the week planner): fn() -> a question, or null; asked before the page is left.
   guard: fn => { p.guard = fn; },
   errorText: (code, placeholders) => self._error(code, placeholders, p.spec),
   notice: KIT.notice, inlineError: KIT.inlineError, button: KIT.button
  };
 }
 // Live values (the glance, a section's readings) follow hass without a redraw.
 _live() {
  const root = this.shadowRoot, p = this._page;
  for (const el of root.querySelectorAll('.list-col [data-live], .glance [data-live]')) el._live?.(this._hass);
  if (p?.status === 'ready') p.spec.live?.(root, this._hass);
 }

 /* ---- drawing ---- */
 _renderShell() {
  const {h} = KIT;
  this.shadowRoot.replaceChildren(h('style', {text: KIT.style + STYLE}), h('div', {class: 'shell' + (this._wide ? ' wide' : '')},
   h('nav', {class: 'list-col', 'aria-label': this.t('Settings')}), h('main', {class: 'page-col'})));
  this._renderList(); this._renderPage();
 }
 _focusKey() {
  const a = this.shadowRoot.activeElement;
  return a ? {key: a.dataset?.fk || a.dataset?.section || (a.matches?.('[data-back]') ? 'back' : null), sel: [a.selectionStart, a.selectionEnd]} : null;
 }
 _refocus(state) {
  if (!state?.key) return;
  const el = this.shadowRoot.querySelector(`[data-fk="${CSS.escape(state.key)}"], [data-section="${CSS.escape(state.key)}"]`)
   || (state.key === 'back' ? this.shadowRoot.querySelector('[data-back]') : null);
  if (!el) return;
  el.focus({preventScroll: true});
  try { if (state.sel[0] != null) el.setSelectionRange(...state.sel); } catch (e) { /* not a text field */ }
 }
 _entry(name) {
  const o = this._overview;
  if (!o) return {available: true};
  const s = (o.sections || []).find(x => x.name === name);
  return s ? {available: s.available} : null;
 }
 _renderList() {
  const nav = this.shadowRoot.querySelector('.list-col');
  if (!nav || !KIT) return;
  const {h, row, notice} = KIT, focus = this._focusKey(), o = this._overview, p = this._page;
  const current = this._route.section;
  this._listDirty = this._dirty();
  nav.hidden = !this._wide && current != null;
  // A section with a list of its own (the rooms) shows it here beside an open item on a wide screen.
  const own = this._wide && p?.item != null && p.spec?.nav ? p.spec.nav(this._navCtx(p)) : null;
  if (own) {
   nav.replaceChildren(h('a', {class: 'back nav-back', href: routeOf(null), 'data-back': 'overview', on: {click: e => { e.preventDefault(); this._go(routeOf(null)); }}},
    KIT.icon('chevron-left', {size: 20}), h('span', {text: this.t('Settings')})), own);
   this._refocus(focus);
   return;
  }
  const parts = [h('header', {class: 'head'}, h('h1', {class: 'title', text: this.t('Settings')}))];
  if (!this.admin) parts.push(notice(this.t('Only an administrator of Home Assistant can change this.'), 'info'));
  if (this._overviewError) parts.push(notice(this._errorText(this._overviewError), 'error'));
  if (this._stale) parts.push(this._reloadNotice('Emthera was updated. Reload the page to use the new version.', 'warning'));
  const list = h('div', {class: 'card list entries'});
  for (const [name, title, icon] of ENTRIES) {
   const s = this._entry(name);
   if (!s) continue;
   const drafted = [...this._drafts.keys()].some(k => k.startsWith(name + '/')) || (current === name && this._dirty());
   list.append(row({label: this.t(title), icon, route: routeOf(name), current: current === name,
    badge: drafted ? this.t('Not saved') : null, disabled: !s.available, data: {section: name},
    onClick: e => { if (e.button || e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); this._go(routeOf(name)); }}));
  }
  if (!o && !this._overviewError) list.replaceChildren(KIT.skeleton('rows', 7));
  parts.push(list);
  nav.replaceChildren(...parts);
  this._refocus(focus);
 }
 _navCtx(p) {
  return {hass: this._hass, lang: this.lang, kit: KIT, t: (k, v) => this.t(k, v), overview: this._overview, item: p.item, model: p.model,
   readOnly: !this.admin, navigate: hash => this._go(hash)};
 }
 _reasonText(reason) {
  return reason === 'connect_e32' ? this.t('Connect the Hub first: Configure → Hub connection.') : '';
 }
 _reloadNotice(text, tone) {
  return KIT.notice(this.t(text), tone, KIT.button(this.t('Reload'), reload, 'outlined', {'data-reload': ''}));
 }
 _errorText(code) { return ERRORS[code] ? this.t(ERRORS[code]) : this.t('The change was not saved. Try again.'); }
 // The installation at a glance (wide screen, nothing open): the rooms, the boiler, what is on, the next holiday.
 _glance() {
  const {h, roomCard, card, row} = KIT, g = this._overview?.glance, hass = this._hass;
  if (!this._overview) return h('div', {class: 'glance'}, KIT.skeleton('cards', 4));
  if (!g) return h('div', {class: 'glance'});
  const go = route => e => { e.preventDefault(); this._go(route); };
  const rooms = (g.rooms || []).map(r => {
   const el = h('div', {class: 'tile', 'data-live': '', 'data-room': r.id}), route = '#room/' + encodeURIComponent(r.id);
   el._live = s => {
    const c = s?.states?.[r.entities?.climate], sensor = s?.states?.[r.entities?.temperature];
    const now = numberOf(c?.attributes?.current_temperature) ?? numberOf(sensor?.state), target = numberOf(c?.attributes?.temperature);
    const [word, tone, icon] = STATES[r.state] || STATES.active;
    const unit = c?.attributes?.temperature_unit || s?.config?.unit_system?.temperature || '°C';
    el.replaceChildren(roomCard({name: r.name, compact: true, emitter: r.emitter === 'floor' ? 'floor' : 'radiator', route, onClick: go(route),
     temperature: now == null ? null : KIT.number(now, s, 1, 1), unit,
     target: target != null && r.state !== 'inactive' ? '→ ' + KIT.degrees(target, unit, s) : null, state: {text: this.t(word), tone, icon}}));
   };
   el._live(hass);
   return el;
  });
  const boiler = g.boiler || {}, activity = h('span', {'data-live': ''});
  activity._live = s => {
   const text = activityWord(s, s?.states?.[boiler.activity], this.lang);
   activity.textContent = text ? '· ' + text : '';
  };
  activity._live(hass);
  const onOff = v => this.t(v ? 'On' : 'Off');
  const flow = [g.smart_warm_up == null ? '' : `${this.t('Smart warm-up')}: ${onOff(g.smart_warm_up)}`,
   g.weather_compensation == null ? '' : `${this.t('Weather compensation')}: ${onOff(g.weather_compensation)}`].filter(Boolean).join(' · ');
  const holiday = g.holiday ? (g.holiday.running || !g.holiday.from ? this.t('Holiday until {until}', {until: KIT.time.moment(hass, g.holiday.until)})
   : this.t('Next holiday: {from} – {until}', {from: KIT.time.date(hass, g.holiday.from), until: KIT.time.date(hass, g.holiday.until)})) : this.t('No holiday planned');
  const lines = h('div', {class: 'card list'},
   row({label: this.t('Boiler'), icon: 'fire', summary: [boiler.name], route: '#heating', onClick: go('#heating'), data: {glance: 'boiler'}}),
   flow ? row({label: this.t('Heating and boiler'), icon: 'thermometer', route: '#heating', onClick: go('#heating'), data: {glance: 'flow'}, summary: [flow]}) : null,
   row({label: this.t('House'), icon: 'calendar', summary: [holiday], route: '#house/mode', onClick: go('#house/mode'), data: {glance: 'holiday'}}));
  lines.querySelector('[data-glance=boiler] .row-label')?.append(activity);
  const tiles = rooms.length ? h('div', {class: 'tiles'}, ...rooms) : h('p', {class: 'help', text: this.t('No rooms yet')});
  return h('div', {class: 'glance', 'data-glance': ''}, h('header', {class: 'head'}, h('h2', {class: 'title', text: this.t('At a glance')})),
   card({title: this.t('Rooms'), icon: 'thermostat', cls: 'glance-rooms'}, tiles), lines);
 }
 _renderPage() {
  const main = this.shadowRoot.querySelector('.page-col');
  if (!main || !KIT) return;
  const {h, frame, notice, button, inlineError} = KIT, focus = this._focusKey(), p = this._page;
  main.hidden = !this._wide && !p;
  if (!p) {
   main.replaceChildren(this._wide ? this._glance() : '');
   return;
  }
  const spec = p.spec || KIT.sections.get(p.section), info = this._overview?.sections?.find(s => s.name === p.section);
  const per = v => (typeof v === 'function' ? v(p.model || {}, p.item) : v);  // a section's title or subtitle per (model, item)
  const title = this.t(per(spec?.title) || TITLES[p.section] || p.section);
  const up = p.item != null && spec?.parent?.(p.item);
  const parent = up ? {route: up.route, label: this.t(up.label)}
   : p.item != null ? {route: routeOf(p.section), label: this.t(TITLES[p.section] || p.section)}
    : this._wide ? null : {route: routeOf(null), label: this.t('Settings')};
  const back = parent && {route: parent.route, label: this.t('Back to {page}', {page: parent.label}),
   onClick: e => { e.preventDefault(); this._go(parent.route); }};
  const {el, body} = frame({title: p.item != null && p.model?.name ? p.model.name : title,
   subtitle: per(spec?.subtitle) ? this.t(per(spec.subtitle)) : null, back});
  el.dataset.page = p.section;
  if (p.status !== 'ready') el.dataset.status = p.status;
  if (p.status === 'stale') {
   body.append(this._reloadNotice('Emthera was updated. Reload the page to use the new version.', 'warning'));
  } else if (p.status === 'fallback' || p.status === 'unloaded') {
   // Configure only for the E32 connection (the one setting that lives there); anything else: reload.
   if (p.status === 'fallback' && info?.reason === 'connect_e32') body.append(notice(this._reasonText(info.reason), 'info',
    button(this.t('Open Configure'), () => this._navigate(this._overview?.configure_path || CONFIGURE), 'outlined', {'data-configure': ''})));
   else body.append(this._reloadNotice('The settings could not be loaded. Reload the page.', 'info'));
  } else if (p.status === 'loading' || p.status === 'waiting') {
   body.append(h('div', {class: 'loading', role: 'status', 'aria-label': this.t('Loading…')}, KIT.skeleton(spec?.skeleton || 'rows', 3)));
  } else if (p.status === 'error' && p.readFailed) {
   // 1.4.10: a read that still fails after the tries says only that; it says nothing about saving.
   body.append(KIT.notice(this.t('These settings could not be read from the Hub.'), 'error',
    button(this.t('Try again'), () => this._openPage(), 'outlined', {'data-retry': ''})));
  } else if (p.status === 'error') {
   // A sentence that says to reload the page gets the button for it.
   const english = spec?.errors?.[p.baseError] || ERRORS[p.baseError] || 'These settings could not be read. Reload the page.';
   const text = english === 'These settings could not be read. Reload the page.' ? this.t(english) : this._error(p.baseError, p.basePlaceholders);
   // X15: a Hub without a password of its own keeps the button it had (the read works again after the choice on the Hub).
   body.append(KIT.notice(text, 'error', english.includes('Reload the page') ? button(this.t('Reload'), reload, 'outlined', {'data-reload': ''})
    : p.baseError === 'e32_no_own_password' ? button(this.t('Try again'), () => this._openPage(), 'outlined', {'data-retry': ''}) : null));
  } else {
   // On a wide screen the list beside it says it already, at the top of the panel.
   if (!this.admin && !this._wide) body.append(notice(this.t('Only an administrator of Home Assistant can change this.'), 'info'));
   if (p.banner) body.append(h('div', {class: 'notice warning banner', role: 'alert', 'data-banner': 'changed_elsewhere'}, KIT.icon('alert', {cls: 'notice-icon'}),
    h('div', {class: 'notice-body'}, h('p', {class: 'notice-title', text: this.t('Changed elsewhere')}),
     h('p', {text: this.t('These settings were changed elsewhere while you were editing. What you changed is kept and marked; the rest now shows what is saved. Save again to keep your changes.')}))));
   if (p.baseError) body.append(p.reload ? h('div', {class: 'reload-error'}, inlineError(this._error(p.baseError, p.basePlaceholders)),
    button(this.t('Reload'), () => this._reread(), 'outlined', {'data-reload': ''})) : inlineError(this._error(p.baseError, p.basePlaceholders)));
   const said = this._said?.key === p.key ? this._said : null;
   if (said) { const box = notice(said.text[0], said.tone, ...said.text.slice(1).map(x => h('p', {text: x}))); box.dataset.said = ''; body.append(box); }
   p.fields = {};
   const content = spec.render(this._ctx(p));
   // A section that draws its own cards (spec.cards) stands on the page; the others get the one form card of 1.4.
   body.append(spec.cards ? content : h('div', {class: 'card form'}, content));
  }
  const bar = h('div', {class: 'savebar', 'data-state': 'idle'}, h('p', {class: 'status', 'aria-live': 'polite', role: 'status'}),
   h('div', {class: 'actions'}, button(this.t('Undo'), () => this._undo(), 'text', {'data-undo': ''}),
    button(this.t('Save'), () => this._save(), 'filled', {'data-save': ''})));
  main.replaceChildren(el, bar);
  this._renderBar();
  this._refocus(focus);
 }
 _renderBar() {
  const bar = this.shadowRoot.querySelector('.savebar'), p = this._page;
  if (!bar) return;
  const changed = this._dirty();
  const state = !p || p.status !== 'ready' || p.reload ? 'idle' : p.saving ? 'saving' : (changed || this._unsaved()) && this.admin ? 'dirty' : p.saved ? 'saved' : 'idle';
  bar.dataset.state = state;
  // A section may word what is unsaved itself (spec.dirtyText(values, model) -> an English key of its catalogue, or null).
  // Saveable without a change (spec.unsaved): the bar says nothing of a change and Undo has nothing to undo.
  let own = null;
  if (state === 'dirty' && changed) { try { own = p.spec?.dirtyText?.(clone(p.values), p.model) || null; } catch (e) { own = null; } }
  bar.querySelector('.status').textContent = {dirty: changed ? this.t(own || 'You changed something.') : '', saving: this.t('Saving…'), saved: this.t('Saved.')}[state] || '';
  for (const b of bar.querySelectorAll('button')) b.disabled = state !== 'dirty' || ('undo' in b.dataset && !changed);
 }
}

/* ---- style: the kit's tokens and components come first; the core adds its frame, rows, notices, save bar, dialog,
   the overview and the glance ---- */
const BOOT = `:host{display:block}.boot{max-width:960px;margin:0 auto;padding:24px 16px;display:grid;gap:12px}
.boot-title{height:26px;width:160px;border-radius:8px;background:var(--divider-color,rgba(0,0,0,.12))}
.boot-bone{height:72px;border-radius:12px;background:var(--card-background-color,#fff);border:1px solid var(--divider-color,rgba(0,0,0,.12))}
.boot-reload{justify-self:start;min-height:44px;padding:8px 18px;border-radius:12px;border:1px solid var(--primary-color,#03a9f4);background:none;
color:var(--primary-color,#03a9f4);font:inherit;font-weight:500;cursor:pointer}`;
const STYLE = `
.shell{display:block;max-width:960px;margin:0 auto;padding:var(--ot-s4)}
.shell.wide{display:grid;grid-template-columns:minmax(260px,320px) minmax(0,960px);gap:var(--ot-s5);align-items:start;padding:var(--ot-s5);max-width:1340px}
.shell.wide .list-col{position:sticky;top:var(--ot-s4)}
.head{margin:0 0 var(--ot-s4);display:grid;gap:var(--ot-s1)}
.title{font-size:var(--ot-text-xl);font-weight:500;line-height:1.25;letter-spacing:-.01em;overflow-wrap:anywhere}.title:focus{outline:none}
.subtitle{color:var(--ot-muted);overflow-wrap:anywhere}
.back{display:inline-flex;align-items:center;gap:2px;min-height:44px;margin:-8px 0 0 -6px;padding-right:8px;color:var(--ot-link);text-decoration:none;font-weight:500;justify-self:start;border-radius:22px}
.nav-back{margin:0 0 var(--ot-s2) -6px}
.list{display:flex;flex-direction:column}
.row{display:flex;align-items:center;gap:var(--ot-s3);width:100%;min-height:56px;padding:var(--ot-s3) var(--ot-s4);border:0;border-top:1px solid var(--ot-divider);
background:none;color:inherit;font:inherit;text-align:left;text-decoration:none;cursor:pointer;transition:background var(--ot-motion)}
.row:first-child{border-top:0}.row:hover .chevron{color:var(--ot-link)}.row:hover .row-label{color:var(--ot-link)}
.row[aria-current=page]{background:color-mix(in srgb,var(--ot-accent) 12%,transparent);box-shadow:inset 3px 0 0 var(--ot-accent)}
.form .row{margin:0 -16px;width:calc(100% + 32px);border-top:1px solid var(--ot-divider)}
.row-text{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}
.row-label{font-size:var(--ot-text-m);font-weight:500;display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}
.row-line{color:var(--ot-muted);font-size:var(--ot-text-s);overflow-wrap:anywhere}.row-value{flex:none;color:var(--ot-muted);white-space:nowrap}
.row.muted .row-label{color:var(--ot-muted)}.chevron{flex:none;display:flex;color:var(--ot-muted)}
.row-label>[data-live]{font-weight:400;color:var(--ot-muted);font-size:var(--ot-text-s)}
.badge{font-size:12px;font-weight:500;padding:1px 8px;border-radius:10px;background:color-mix(in srgb,var(--ot-warn) 22%,var(--ot-surface));
color:color-mix(in srgb,var(--ot-warn) 35%,var(--ot-text))}
.notice{display:flex;gap:var(--ot-s3);align-items:flex-start;margin:0 0 var(--ot-s4);padding:var(--ot-s3) var(--ot-s4);border-radius:var(--ot-radius);
border:1px solid color-mix(in srgb,var(--ot-accent) 35%,var(--ot-divider));background:color-mix(in srgb,var(--ot-accent) 8%,var(--ot-surface));overflow-wrap:anywhere}
.notice-icon{color:color-mix(in srgb,var(--ot-accent) 60%,var(--ot-text));margin-top:1px}.notice-body{flex:1 1 auto;min-width:0;display:grid;gap:4px}
.notice.warning{border-color:color-mix(in srgb,var(--ot-warn) 60%,var(--ot-divider));background:color-mix(in srgb,var(--ot-warn) 12%,var(--ot-surface))}
.notice.warning .notice-icon{color:color-mix(in srgb,var(--ot-warn) 50%,var(--ot-text))}
.notice.error{border-color:color-mix(in srgb,var(--ot-error) 55%,var(--ot-divider));background:color-mix(in srgb,var(--ot-error) 9%,var(--ot-surface))}
.notice.error .notice-icon{color:color-mix(in srgb,var(--ot-error) 75%,var(--ot-text))}
.notice .btn{margin-top:6px;justify-self:start}.notice-title{font-weight:500}
.inline-error,.error{color:color-mix(in srgb,var(--ot-error) 80%,var(--ot-text))}.inline-error{display:flex;gap:8px;align-items:center;margin:0 2px var(--ot-s4);font-weight:500}
.reload-error{display:grid;justify-items:start;gap:var(--ot-s2);margin:0 2px var(--ot-s4)}.reload-error .inline-error{margin:0}
.loading{padding:0}
.savebar{position:sticky;bottom:12px;z-index:3;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin-top:var(--ot-s4);padding:10px 12px 10px 16px;
background:var(--ot-surface);border:1px solid var(--ot-divider);border-radius:var(--ot-radius);box-shadow:0 4px 24px rgba(0,0,0,.18);animation:ot-up var(--ot-motion)}
.savebar .status{flex:1 1 180px;font-weight:500}.savebar .actions{display:flex;gap:8px;margin-left:auto}
.savebar[data-state=idle]{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);padding:0;border:0;margin:0;animation:none}
.savebar[data-state=saved] .actions{display:none}.savebar[data-state=saved] .status{color:color-mix(in srgb,var(--ot-ok) 60%,var(--ot-text))}
@keyframes ot-up{from{transform:translateY(12px);opacity:0}to{transform:none;opacity:1}}
dialog.confirm{border:0;border-radius:var(--ot-radius);padding:var(--ot-s5);max-width:min(440px,calc(100vw - 32px));background:var(--ot-surface);color:var(--ot-text);box-shadow:0 12px 40px rgba(0,0,0,.3)}
dialog.confirm::backdrop{background:rgba(0,0,0,.45)}dialog.confirm h3{margin:0 0 8px;font-size:var(--ot-text-l);font-weight:500}dialog.confirm p+p{margin-top:var(--ot-s3)}
dialog.confirm .actions{display:flex;justify-content:flex-end;flex-wrap:wrap;gap:8px;margin-top:var(--ot-s5)}
.ot-card.form{padding:var(--ot-s4) var(--ot-s4) var(--ot-s1)}.ot-card.form>.ot-card-head{margin-bottom:0}
.glance{display:grid;gap:var(--ot-s3)}.glance .head{margin-bottom:var(--ot-s1)}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:var(--ot-s2)}.tile{display:grid}
.glance-rooms .ot-room{background:var(--ot-raised)}
@media(max-width:420px){.shell{padding:var(--ot-s3) var(--ot-s2)}.form .row{margin:0 -12px;width:calc(100% + 24px)}}`;

/* ---- registration ---------------------------------------------------------------------------------------------- */
// As the other cards: define again (a fresh subclass) whenever a scoped-registry polyfill lost the element.
const ensureDefined = (name, cls) => {
 let own = cls;
 const check = () => {
  try { if (!customElements.get(name)) { customElements.define(name, own); own = class extends cls {}; } }
  catch (e) { own = class extends cls {}; }
 };
 check();
 if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', check, {once: true});
 if (document.readyState !== 'complete') window.addEventListener('load', check, {once: true});
 for (const ms of [0, 250, 1000, 3000, 10000]) setTimeout(check, ms);
 window.addEventListener('location-changed', check);
 document.addEventListener('visibilitychange', check);
 // The first 30 seconds, while Home Assistant's own elements settle; then only on navigation and when the page shows again.
 const every = setInterval(check, 500);
 setTimeout(() => clearInterval(every), 30000);
 return check;
};
// A kit already on the page (loaded before this module) is adopted at once.
if (window.OpenThermostatSettingsKit?.version >= 2) adopt(window.OpenThermostatSettingsKit);
ensureDefined('openthermostat-settings', OpenThermostatSettings);
window.customCards = window.customCards || [];
if (!window.customCards.some(c => c.type === 'openthermostat-settings'))
 window.customCards.push({type: 'openthermostat-settings', name: 'Emthera settings', description: 'The settings of an Emthera installation: rooms, house, heating and more, in one place.'});
