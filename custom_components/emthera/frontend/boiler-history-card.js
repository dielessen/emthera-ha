/* The Boiler view's "Recent boiler messages" card (Emthera, BOILER-HISTORY-1, repaired in BOILER-HISTORY-2): what the
   boiler reported that was not normal operation, newest first, in plain words.

   The list is kept by the integration (boiler_history.py: faults, blockings, lockouts, service or test mode and
   maintenance messages, judged exactly as the display-code sensor judges them; a code that flickers back within five
   minutes is one entry; the last 50 survive a restart). This card only asks for it, through the integration's
   websocket command emthera/boiler_history, and draws it: per line the code, what it means, the class as a word (the
   sensor's own: "Fault", "Lockout"; never a colour alone), the day and time, and how long it was seen ("still going"
   while it shows). When Home Assistant or the device was away during a message, a line under it says so and the length
   is only the time it was seen. The advice (what to do) opens under a line when it is tapped or Enter is pressed, one
   at a time. Codes the boiler's list does not know are not messages: they sit under the messages in a small block that
   is closed until it is opened, with one sentence (often normal operation; a code that stays or a cold house is a
   reason to look it up in the boiler's manual) and per code how often and when it showed and how long it stayed the
   last time; no alarm colour. A code that is on the display now opens the block, its line says so in words, and the
   card then never shows the calm "nothing recorded" sentence with its check mark. With nothing to show the card says
   so in one calm sentence. The
   words come from the integration in the viewer's language, so English and Dutch read the same list; this file only
   carries the title and the "could not be read" sentence for the moment the integration cannot answer.

   It asks when it shows, when the display code changes (the boiler just said something; a change that comes while a
   read is on its way is asked for right after it), once a minute while it is on the page (a message ends five minutes
   after its code left, with no state change) and never after it left the page. Nothing talks to the E32 or the boiler
   from here. */
const TEXT = {en: {title: 'Recent boiler messages', failed: 'The boiler messages could not be read.', advice: 'What to do'},
 nl: {title: 'Laatste ketelmeldingen', failed: 'De ketelmeldingen konden niet worden gelezen.', advice: 'Wat te doen'}};
const TONE = {fault: 'error', locking: 'error', blocking: 'warning', service: 'info', maintenance: 'info'};
const TICK_MS = 60000;
const NBSP = '\u00a0';
// Material Design Icons (v7.4.47, Apache 2.0), inline: the test environment has no ha-icon and neither needs one.
const ICON_PATHS = {
 'chevron-down': 'M7.41,8.58L12,13.17L16.59,8.58L18,10L12,16L6,10L7.41,8.58Z',
 'check-circle-outline': 'M12 2C6.5 2 2 6.5 2 12S6.5 22 12 22 22 17.5 22 12 17.5 2 12 2M12 20C7.6 20 4 16.4 4 12S7.6 4 12 4 20 7.6 20 12 16.4 20 12 20M16.59 7.58L10 14.17L7.41 11.59L6 13L10 17L18 9L16.59 7.58Z'};
const STYLE = `:host{display:block;
--ot-space:8px;--ot-radius:12px;--ot-radius-s:8px;--ot-touch:44px;--ot-motion:150ms ease;
--ot-text-xl:22px;--ot-line-xl:28px;--ot-text-l:17px;--ot-line-l:24px;--ot-text-m:15px;--ot-line-m:22px;--ot-text-s:14px;--ot-line-s:20px;
--ot-bg:var(--card-background-color);--ot-fg:var(--primary-text-color);--ot-fg-2:var(--secondary-text-color);
--ot-line:var(--divider-color);--ot-accent:var(--primary-color);--ot-on-accent:var(--text-primary-color, #fff);
--ot-heat-ink:#a1500f;--ot-heat-fill:#fbe9db;--ot-along-ink:#886100;--ot-along-fill:#f8efcf;--ot-water-ink:#1f5fa8;--ot-water-fill:#dde9f8;
--ot-rest-ink:#5f6368;--ot-rest-fill:#ebedf0;--ot-attention-ink:#b3261e;--ot-attention-fill:#f9dedc;
/* CONTRACT-1.4.1 §8 (amended): filled buttons and text buttons, readable on HA's default accent */
--ot-fill:color-mix(in srgb,var(--ot-accent) 72%,#000);--ot-link:color-mix(in srgb,var(--ot-accent) 60%,var(--ot-fg));
color:var(--ot-fg)}
:host([data-theme="dark"]){--ot-heat-ink:#f0a060;--ot-heat-fill:rgba(240,160,96,.18);--ot-along-ink:#e6c35c;--ot-along-fill:rgba(230,195,92,.18);
--ot-water-ink:#7fb3f0;--ot-water-fill:rgba(127,179,240,.18);--ot-rest-ink:#b0b4ba;--ot-rest-fill:rgba(176,180,186,.18);
--ot-attention-ink:#f2857c;--ot-attention-fill:rgba(242,133,124,.18)}
.ic{display:flex;flex:none;width:var(--ic,24px);height:var(--ic,24px)}.ic svg{display:block;width:100%;height:100%}
ha-card{display:block;overflow:hidden;border-radius:var(--ot-radius);color:var(--ot-fg)}
p{margin:0}
.wrap{container:msg/inline-size}
.list{display:block}
.item+.item{border-top:1px solid var(--ot-line)}
.row{display:grid;grid-template-columns:auto minmax(0,1fr) auto;grid-template-areas:"chip meaning chevron" "chip meta chevron" "chip note chevron";gap:2px 12px;
align-items:center;min-height:var(--ot-touch);padding:12px 16px;cursor:pointer;box-sizing:border-box}
.row:hover{background:color-mix(in srgb,var(--ot-fg) 4%,transparent)}
.row:focus{outline:none}.row:focus-visible{outline:2px solid var(--ot-accent);outline-offset:-3px}
.code{grid-area:chip;align-self:start;margin-top:1px;min-width:40px;padding:3px 8px;border-radius:var(--ot-radius-s);
font-size:var(--ot-text-m);line-height:var(--ot-line-s);font-weight:600;text-align:center;letter-spacing:.02em;
color:var(--ink);background:var(--fill);box-sizing:border-box}
.meaning{grid-area:meaning;font-size:var(--ot-text-m);line-height:var(--ot-line-m);overflow-wrap:anywhere;text-wrap:pretty}
.meta{grid-area:meta;display:flex;flex-wrap:wrap;gap:0 6px;font-size:var(--ot-text-s);line-height:var(--ot-line-s);color:var(--ot-fg-2)}
.cls{font-weight:500}
.cls::after{content:'·' / '';margin-left:6px;font-weight:400}
.meta>.length{flex-basis:100%}
.cls,.when,.length{overflow-wrap:anywhere}
.note{grid-area:note;font-size:var(--ot-text-s);line-height:var(--ot-line-s);color:var(--ot-fg-2);overflow-wrap:anywhere;text-wrap:pretty}
.chev{grid-area:chevron;--ic:20px;color:var(--ot-fg-2);transition:transform var(--ot-motion)}
.row[aria-expanded="true"] .chev{transform:rotate(180deg)}
.tone-error{--ink:var(--ot-attention-ink);--fill:var(--ot-attention-fill)}
.tone-warning{--ink:var(--ot-along-ink);--fill:var(--ot-along-fill)}
.tone-info{--ink:var(--ot-water-ink);--fill:var(--ot-water-fill)}
.tone-rest{--ink:var(--ot-rest-ink);--fill:var(--ot-rest-fill)}
.advice{padding:0 16px 14px 84px;font-size:var(--ot-text-m);line-height:var(--ot-line-m);overflow-wrap:anywhere;text-wrap:pretty}
.advice .adv-label{display:block;margin-bottom:2px;font-size:var(--ot-text-s);line-height:var(--ot-line-s);font-weight:500;color:var(--ot-fg-2)}
.empty,.failed{display:flex;align-items:center;gap:12px;padding:16px;font-size:var(--ot-text-m);line-height:var(--ot-line-m);color:var(--ot-fg-2)}
.empty .ic{--ic:24px;color:var(--ot-rest-ink)}
.unknown{border-top:1px solid var(--ot-line)}
.unknown summary{display:flex;align-items:center;gap:8px;min-height:var(--ot-touch);padding:0 16px;box-sizing:border-box;cursor:pointer;
list-style:none;font-size:var(--ot-text-m);line-height:var(--ot-line-m);color:var(--ot-fg-2)}
.unknown summary::-webkit-details-marker{display:none}
.unknown summary:focus{outline:none}.unknown summary:focus-visible{outline:2px solid var(--ot-accent);outline-offset:-3px}
.unknown summary .chev{margin-left:auto}
.unknown[open] summary .chev{transform:rotate(180deg)}
.unote{padding:0 16px 8px;font-size:var(--ot-text-s);line-height:var(--ot-line-s);color:var(--ot-fg-2);overflow-wrap:anywhere;text-wrap:pretty}
.ulist{list-style:none;margin:0;padding:0 0 8px}
.urow{display:grid;grid-template-columns:auto minmax(0,1fr);gap:2px 12px;align-items:center;padding:8px 16px}
.urow .code{grid-area:auto;grid-row:span 2}
.umain{font-size:var(--ot-text-m);line-height:var(--ot-line-m);overflow-wrap:anywhere}
.umeta{font-size:var(--ot-text-s);line-height:var(--ot-line-s);color:var(--ot-fg-2);overflow-wrap:anywhere}
.unow{font-weight:600}
@container msg (min-width:560px){
.row{grid-template-columns:auto minmax(0,1fr) auto auto;grid-template-areas:"chip meaning meta chevron" "chip note meta chevron";gap:0 16px;align-items:center;padding:12px 20px}
.code{align-self:center;margin-top:0}
.meta{justify-content:flex-end;text-align:right;min-width:150px;max-width:260px}
.note{margin-top:2px}
.advice{padding:0 20px 14px 92px}
.unknown summary{padding:0 20px}.unote{padding:0 20px 8px}.urow{padding:8px 20px}}
@container msg (max-width:360px){.row{padding:12px}.advice{padding:0 12px 14px 12px}
.unknown summary{padding:0 12px}.unote{padding:0 12px 8px}.urow{padding:8px 12px}}`;

const locale = hass => hass?.locale?.language || hass?.language || 'en';
const base = hass => String(locale(hass)).toLowerCase().split('-')[0];
const darkOf = hass => {
 if (typeof hass?.themes?.darkMode === 'boolean') return hass.themes.darkMode;
 try { return window.matchMedia('(prefers-color-scheme: dark)').matches; } catch (e) { return false; }
};
const theme = (host, hass) => { if (darkOf(hass)) host.setAttribute('data-theme', 'dark'); else host.removeAttribute('data-theme'); };
const capital = (text, lang) => text ? text[0].toLocaleUpperCase(lang) + text.slice(1) : '';
const SVG = 'http://www.w3.org/2000/svg';
const make = (tag, attrs = {}, text) => {
 const e = tag.startsWith('svg:') ? document.createElementNS(SVG, tag.slice(4)) : document.createElement(tag);
 for (const [k, v] of Object.entries(attrs)) if (v !== null && v !== undefined && v !== false) e.setAttribute(k, v);
 if (text !== undefined) e.textContent = text;
 return e;
};
const icon = name => {
 const box = make('span', {class: 'ic', 'data-icon': name}), svg = make('svg:svg', {viewBox: '0 0 24 24', 'aria-hidden': 'true', focusable: 'false'});
 svg.append(make('svg:path', {d: ICON_PATHS[name], fill: 'currentColor'}));
 box.append(svg);
 return box;
};

class OpenThermostatBoilerHistory extends HTMLElement {
 constructor() {
  super(); this.attachShadow({mode: 'open'});
  this._key = null; this._gen = 0; this._timer = null; this._busy = false; this._again = false; this._data = null;
  this._failed = false; this._open = null; this._unknownOpen = false; this._now = '';
 }
 setConfig(config) {
  if (!config || typeof config.entry_id !== 'string' || !config.entry_id)
   throw new Error('This card needs the Emthera installation (entry_id); the Emthera dashboard adds it for you.');
  this._config = {entry_id: config.entry_id, code: typeof config.code === 'string' && config.code.includes('.') ? config.code : undefined};
  this._key = null; this._data = null; this._failed = false; this._open = null; this._unknownOpen = false; this._now = '';
  this._gen++; this._busy = false; this._again = false;
  this.arm();
  if (this._hass) { this.load(); this.render(); }
 }
 set hass(hass) {
  const first = !this._hass;
  this._hass = hass;
  if (!this._config) return;
  // Only the display code, the language, the theme, the time format or the time zone redraws; the first two ask again.
  // Home Assistant sets hass on every change in the house.
  const key = [this._config.code ? hass?.states?.[this._config.code] : null, locale(hass), darkOf(hass),
   hass?.locale?.time_format, hass?.config?.time_zone];
  if (this._key && key.length === this._key.length && key.every((v, i) => v === this._key[i])) return;
  const reload = !this._key || key[0] !== this._key[0] || key[1] !== this._key[1];
  this._key = key;
  if (reload || first) this.load();
  this.render();
 }
 connectedCallback() {
  this.arm();
  if (this._hass && this._config && !this._data && !this._busy) this.load();
 }
 disconnectedCallback() {
  clearInterval(this._timer); this._timer = null;
  this._gen++; this._busy = false; this._again = false;  // what is still on its way is dropped when it comes
 }
 arm() {
  if (this.isConnected && !this._timer) this._timer = setInterval(() => this.load(), TICK_MS);
  else if (!this.isConnected && this._timer) { clearInterval(this._timer); this._timer = null; }
 }
 getCardSize() { return 4; }
 getGridOptions() { return {columns: 'full'}; }
 async load() {
  const hass = this._hass;
  if (!hass || !this._config || !this.isConnected || typeof hass.callWS !== 'function') return;
  // Asked while a read is on its way (the display code changed in that moment): once more right after it.
  if (this._busy) { this._again = true; return; }
  const gen = this._gen;
  this._busy = true; this._again = false;
  try {
   const result = await hass.callWS({type: 'emthera/boiler_history', entry_id: this._config.entry_id, language: locale(hass)});
   if (gen !== this._gen) return;
   this._data = result && Array.isArray(result.episodes) ? result : null; this._failed = !this._data;
  } catch (e) {
   if (gen !== this._gen) return;
   this._failed = true;  // an older answer stays on the card; the sentence only stands where there is nothing else
  }
  this._busy = false;
  this.render();
  if (this._again) { this._again = false; this.load(); }
 }
 // A text: the integration's (in the viewer's language), else this file's English or Dutch.
 t(key) {
  const own = this._data?.labels?.[key];
  if (typeof own === 'string' && own) return own;
  const text = TEXT[base(this._hass)] || TEXT.en;
  return text[key] || TEXT.en[key] || '';
 }
 // "Today 08:55", "Yesterday 08:30", "14 Oct 20:21", "14 Oct 2025 20:21" (another year shows it): the viewer's language
 // and Home Assistant's time zone; `lower` for the middle of a line ("last seen today 07:55").
 when(seconds, lower = false) {
  const hass = this._hass, lang = locale(hass), timeZone = hass?.config?.time_zone || undefined;
  const hour12 = hass?.locale?.time_format === '12' ? true : hass?.locale?.time_format === '24' ? false : undefined;
  const at = new Date(seconds * 1000);
  const day = d => { try { return new Intl.DateTimeFormat('en-CA', {timeZone, year: 'numeric', month: '2-digit', day: '2-digit'}).format(d); } catch (e) { return d.toISOString().slice(0, 10); } };
  const today = day(new Date(Date.now())), diff = Math.round((Date.parse(today) - Date.parse(day(at))) / 86400000);
  let time, label;
  try {
   time = new Intl.DateTimeFormat(lang, {timeZone, hour: '2-digit', minute: '2-digit', hour12, ...(hour12 === false ? {hourCycle: 'h23'} : {})}).format(at);
   if (diff === 0 || diff === 1) {
    label = new Intl.RelativeTimeFormat(lang, {numeric: 'auto'}).format(-diff, 'day');
    if (!lower) label = capital(label, lang);
   } else {
    const year = day(at).slice(0, 4) !== today.slice(0, 4) ? {year: 'numeric'} : {};
    label = new Intl.DateTimeFormat(lang, {timeZone, day: 'numeric', month: 'short', ...year}).format(at);
   }
  } catch (e) { return at.toISOString().slice(0, 16).replace('T', ' '); }
  return label + NBSP + time;
 }
 row(row) {
  const tone = TONE[row.cls] || 'info', open = this._open === row.id, lang = locale(this._hass);
  const item = make('div', {class: 'item'});
  const line = make('div', {class: 'row tone-' + tone, 'data-id': row.id, 'data-tone': tone, 'data-focus': row.id, role: 'button',
   tabindex: '0', 'aria-expanded': open ? 'true' : 'false'});
  line.append(make('span', {class: 'code'}, row.code), make('p', {class: 'meaning'}, row.meaning));
  const meta = make('p', {class: 'meta'});
  meta.append(make('span', {class: 'cls'}, capital(row.class_text, lang)), make('span', {class: 'when'}, this.when(row.start)),
   make('span', {class: 'length'}, row.length_text || row.duration_text));
  line.append(meta);
  if (row.note) line.append(make('p', {class: 'note'}, row.note));
  const chev = icon('chevron-down'); chev.classList.add('chev');
  line.append(chev);
  const toggle = () => { this._open = this._open === row.id ? null : row.id; this.render(); };
  line.addEventListener('click', toggle);
  line.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });
  item.append(line);
  if (open) {
   const advice = make('p', {class: 'advice'});
   advice.append(make('span', {class: 'adv-label'}, this.t('advice')), make('span', {class: 'adv-text'}, row.advice || this.t('no_advice')));
   item.append(advice);
  }
  return item;
 }
 // The codes this boiler's list does not know: under the messages, closed until opened (kept open over a redraw).
 unknown(entries) {
  const lang = locale(this._hass);
  const box = make('details', {class: 'unknown'}), summary = make('summary', {'data-focus': 'unknown'});
  const chev = icon('chevron-down'); chev.classList.add('chev');
  summary.append(make('span', {class: 'utitle'}, `${this.t('unknown_title')} (${entries.length})`), chev);
  const list = make('ul', {class: 'ulist'});
  for (const entry of entries) {
   // When it showed, and how long it stayed the last time (the time watched, as for a message).
   const seen = [entry.count > 1
    ? `${this.t('first_seen')} ${this.when(entry.first, true)} · ${this.t('last_seen')} ${this.when(entry.last, true)}`
    : this.when(entry.last), entry.length_text].filter(Boolean).join(' · ');
   const li = make('li', {class: entry.now ? 'urow now' : 'urow', 'data-code': entry.code});
   const main = make('span', {class: 'umain'}), rest = [entry.cause_text, entry.count_text].filter(Boolean).join(' · ');
   // The code on the display now is marked in words (no alarm colour).
   if (entry.now) main.append(make('span', {class: 'unow'}, this.t('on_display')), ' · ' + rest);
   else main.append(capital(rest, lang));
   li.append(make('span', {class: 'code tone-rest'}, entry.code), main, make('span', {class: 'umeta'}, seen));
   list.append(li);
  }
  box.append(summary, make('p', {class: 'unote'}, this.t('unknown_note')), list);
  // A code on the display now opens the block (each time another one comes on); the viewer can close it again.
  const now = entries.filter(entry => entry.now).map(entry => `${entry.code}/${entry.cause ?? ''}`).join(',');
  if (now && now !== this._now) this._unknownOpen = true;
  this._now = now;
  box.open = this._unknownOpen;
  // The click comes before the toggle (which is a later task): a redraw in between keeps it.
  summary.addEventListener('click', () => { this._unknownOpen = !box.open; });
  box.addEventListener('toggle', () => { if (box.isConnected) this._unknownOpen = box.open; });
  return box;
 }
 render() {
  const hass = this._hass, config = this._config;
  if (!hass || !config) return;
  const root = this.shadowRoot, focused = root.activeElement?.dataset?.focus;
  theme(this, hass);
  const card = make('ha-card', darkOf(hass) ? {class: 'dark'} : {});
  const wrap = make('div', {class: 'wrap', role: 'group', 'aria-label': this.t('title')});
  card.append(wrap);
  const data = this._data, rows = data?.episodes || [], unknown = data?.unknown || [];
  if (data?.unreadable) wrap.append(make('p', {class: 'failed'}, this.t('unreadable')));
  else if (rows.length) {
   const list = make('div', {class: 'list'});
   list.append(...rows.map(row => this.row(row)));
   wrap.append(list);
  } else if (data && !unknown.some(entry => entry.now)) {
   // The calm sentence with its check mark only while no code that is not in the list is on the display.
   const empty = make('p', {class: 'empty'}); empty.append(icon('check-circle-outline'), make('span', {}, this.t('empty')));
   wrap.append(empty);
  } else if (this._failed) wrap.append(make('p', {class: 'failed'}, this.t('failed')));
  if (!data?.unreadable && unknown.length) wrap.append(this.unknown(unknown));
  root.replaceChildren(make('style', {}, STYLE), card);
  if (focused) root.querySelector(`[data-focus="${focused}"]`)?.focus({preventScroll: true});
 }
}
// Other dashboard cards (HACS resources) may later replace window.customElements with a scoped-registry
// polyfill whose get() does not see elements defined before it; Home Assistant then reports "Custom element
// doesn't exist". So: define now, and again (a fresh subclass) whenever the registry in use lacks the element.
// Never throws. (The same guard as e32-week-card.js, room-status-card.js, heating-curve-card.js and house-card.js.)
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
 // A HACS card may replace window.customElements later: a cheap check every 0.5 s puts the element back in the
 // registry in use, and Home Assistant's error card then rebuilds the card. Only for the first 30 s, when the other
 // cards load; after that a navigation (location-changed) or the page coming back into view checks again, so no
 // timer runs for ever on a wall tablet.
 const timer = setInterval(check, 500);
 setTimeout(() => clearInterval(timer), 30000);
 document.addEventListener('visibilitychange', check);
 return check;
};
// 1.4.14 (C12): the fault codes of the chosen OpenTherm family, as the Hub's page Boiler shows them (data/html/ot-boiler.js,
// makeFaultList): one closed line, a search field, eight codes and a button for the rest, in the maker's words. The list is
// asked from the integration when the line opens. The words are the Hub's own (test_ot_fault_codes.py).
const CODES_TEXT = {en: {title: 'Fault codes of this boiler', look: "Look up the code on your boiler's display.",
  search: 'Search a code or word', all: 'Show all {n}', none: "No code found. Also check your boiler's manual.",
  from: "From the maker's manual.", loading: 'Loading the list…', failed: 'The list could not be loaded.',
  severity: ['Normal', 'Waiting', 'Service', 'Boiler waits', 'Reset needed', 'Fault']},
 nl: {title: 'Storingscodes van deze ketel', look: 'Zoek de code die op het display van je ketel staat.',
  search: 'Zoek een code of woord', all: 'Toon alle {n}', none: 'Geen code gevonden. Kijk ook in de handleiding van je ketel.',
  from: 'Uit de handleiding van de maker.', loading: 'De lijst wordt geladen…', failed: 'De lijst is niet te laden.',
  severity: ['Normaal', 'Wacht', 'Service', 'Ketel wacht', 'Reset nodig', 'Storing']}};
const FIRST_CODES = 8;
const plain = s => s.toLowerCase().replace(/[^a-z0-9]/g, ''), lead = s => plain(s.replace(/(^|\D)0+(?=\d)/g, '$1'));  // F28 finds F.028
// The codes that fit a search, the exact one first (the Hub's own rule).
const findCodes = (rows, typed) => {
 const q = typed.trim(), qn = plain(q), ql = lead(q);
 const rank = r => !q || plain(r[0]) === qn || lead(r[0]) === ql ? 0 : plain(r[0]).startsWith(qn) ? 1 : 2;
 return rows.filter(r => !q || (qn && plain(r[0]).includes(qn)) || (/\d/.test(q) && ql === qn && lead(r[0]).startsWith(ql))
  || r[2].toLowerCase().includes(q.toLowerCase())).sort((a, b) => rank(a) - rank(b));
};
const CODES_STYLE = `:host{display:block;color:var(--primary-text-color)}
ha-card{display:block;border-radius:12px;font-size:15px;line-height:22px}p{margin:0}
summary{display:flex;align-items:center;gap:8px;min-height:44px;padding:0 16px;cursor:pointer;font-weight:500}
summary::-webkit-details-marker{display:none}.ic{display:flex;flex:none;width:20px;height:20px}.ic svg{width:100%;height:100%}
.chev{margin-left:auto;color:var(--secondary-text-color)}[open] .chev{transform:rotate(180deg)}
.body{display:grid;gap:8px;padding:0 16px 16px}
input{width:100%;box-sizing:border-box;min-height:44px;padding:0 14px;border:1px solid var(--divider-color);border-radius:10px;
background:var(--secondary-background-color);color:inherit;font:inherit;font-size:16px}
ul{list-style:none;margin:0;padding:0}li{display:grid;gap:2px;padding:9px 0;border-top:1px solid var(--divider-color)}
.head{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px}.code{font-weight:700;font-size:17px}
.sev,.small{font-size:14px;line-height:20px;color:var(--secondary-text-color)}
.sev[data-sv="4"],.sev[data-sv="5"]{color:var(--error-color)}.sev[data-sv="2"],.sev[data-sv="3"]{color:var(--warning-color)}
.text{overflow-wrap:anywhere}
button{min-height:44px;border:1px solid var(--divider-color);border-radius:10px;background:var(--secondary-background-color);
color:inherit;font:inherit;font-weight:600;cursor:pointer}[hidden]{display:none!important}`;

class OpenThermostatFaultCodes extends HTMLElement {
 constructor() { super(); this.attachShadow({mode: 'open'}); this._lang = null; this._rows = null; this._all = false; this._busy = false; }
 setConfig(config) {
  if (!config || !Number.isInteger(config.family))
   throw new Error('This card needs the boiler family (family); the Emthera dashboard adds it for you.');
  this._config = {family: config.family};
  this._lang = null;
  if (this._hass) this.render();
 }
 set hass(hass) {
  this._hass = hass;
  if (this._config && base(hass) !== this._lang) this.render();  // only the language redraws: what is typed stays
 }
 getCardSize() { return 1; }
 getGridOptions() { return {columns: 'full'}; }
 t(key) { return (CODES_TEXT[this._lang] || CODES_TEXT.en)[key]; }
 render() {
  this._lang = base(this._hass); this._rows = null; this._all = false; this._busy = false;
  const card = make('ha-card'), fold = make('details'), body = make('div', {class: 'body'});
  const input = make('input', {type: 'search', placeholder: this.t('search'), 'aria-label': this.t('search'), autocomplete: 'off',
   enterkeyhint: 'search', spellcheck: 'false'});
  const state = make('p', {class: 'small', 'data-state': ''}, this.t('loading')), list = make('ul');
  const more = make('button', {type: 'button'}), none = make('p', {role: 'status'}, this.t('none'));
  more.hidden = true; none.hidden = true;
  body.append(make('p', {}, this.t('look')), input, state, list, more, none, make('p', {class: 'small'}, this.t('from')));
  const chev = icon('chevron-down'), summary = make('summary', {}, this.t('title'));
  chev.classList.add('chev'); summary.append(chev);
  fold.append(summary, body);
  card.append(fold);
  const draw = () => {
   if (!this._rows) return;
   const hit = findCodes(this._rows, input.value);
   list.replaceChildren(...(this._all ? hit : hit.slice(0, FIRST_CODES)).map(([code, severity, text]) => {
    const row = make('li'), head = make('div', {class: 'head'});
    head.append(make('span', {class: 'code'}, code), make('span', {class: 'sev', 'data-sv': severity}, this.t('severity')[severity]));
    row.append(head, make('span', {class: 'text'}, text));
    return row;
   }));
   more.hidden = this._all || hit.length <= FIRST_CODES; more.textContent = this.t('all').replace('{n}', hit.length);
   none.hidden = hit.length > 0;
  };
  const load = async () => {
   if (this._rows || this._busy || typeof this._hass?.callWS !== 'function') return;
   const lang = this._lang;
   this._busy = true; state.hidden = false; state.textContent = this.t('loading');
   try {
    const answer = await this._hass.callWS({type: 'emthera/fault_codes', family: this._config.family, language: lang});
    if (lang !== this._lang) return;
    this._rows = answer.codes; state.hidden = true; draw();
   } catch (e) { state.textContent = this.t('failed'); }  // opening the line again tries again
   this._busy = false;
  };
  fold.addEventListener('toggle', () => { if (fold.open) load(); });
  input.addEventListener('input', () => { this._all = false; draw(); });
  more.addEventListener('click', () => { this._all = true; draw(); });
  this.shadowRoot.replaceChildren(make('style', {}, CODES_STYLE), card);
 }
}
ensureDefined('openthermostat-boiler-history', OpenThermostatBoilerHistory);
ensureDefined('openthermostat-fault-codes', OpenThermostatFaultCodes);
window.customCards = window.customCards || [];
if (!window.customCards.some(c => c.type === 'openthermostat-boiler-history'))
 window.customCards.push({type: 'openthermostat-boiler-history', name: 'Emthera boiler messages',
  description: 'The last faults, lockouts and maintenance messages of the boiler, with their meaning and what to do; codes the boiler\'s list does not know are kept apart.'});
