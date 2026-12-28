/* The Overview's house card (OpenThermostat, E32 rc.5): the house at a glance, from Home Assistant alone.

   One wide card on top of the Overview (dashboard.py, room_overview.HOUSE_CARD_TYPE). A band in the full colour of
   what the boiler does now, its words in white ("Heating · water 41 °C" in orange, hot water in blue, "Boiler
   resting" in grey; "Attention: …" in red while there is a problem, a tap leads to Repairs and "All reasons" lists
   them) with the house mode as a chip on it; under it today's figures, large, between thin lines, two by two on a
   phone and in one row on a wide card: hot water, gas today with its last 7 days beside it and the average day under it, and burner starts
   today (heating too while the band shows a problem, which then cannot say it); then the day so far, a strip from
   midnight to now (heating, hot water, keeping warm; with a hot water tank charging the tank instead of keeping warm,
   1.4.2) with the hours and "now" under it. The layout, sizes and
   spacing are the owner's sketch (rc.5 design, Main/Overzicht-donker/Overzicht-desktop).
   HA 1.0.0rc7 completes the desktop sketch: the band also says the burner power and the boiler's display code
   ("burner 37 % · code -H"; on a wide card on its right before the house mode chip, on a phone under the words), the
   hot water figure its temperature ("water 65 °C") and the burner starts how many came in the last hour; each only
   while its entity is in the card's config (modulation, code, dhw, starts_hour) and has a value.

   Only Home Assistant is read: the states of the entities in the card's config, the boiler activity since
   midnight (history/history_during_period: again when the activity changes, at most every 5 minutes; the
   changes in between come from the state itself) and the statistics of gas and burner starts (the 7 whole days
   before today by recorder/statistics_during_period, today by recorder/statistic_during_period as Home Assistant's own
   statistic card asks it; at most every 10 minutes and when the day changes). Nothing talks to the E32. "Today"
   is the house's day (Home Assistant's time zone), the day of the E32's own counters and of the statistics.

   The same module draws the Learning view's "Yesterday in figures" (custom:openthermostat-yesterday,
   room_overview.YESTERDAY_CARD_TYPE): the scoreboard's four headline figures, two by two and large as the sketch
   (Leren), each from its own sensor (scoreboard.py): the lead room warm on time, burner starts per heating hour, gas
   for heating and the degree-days. It reads states only.

   The words are the integration's translations (strings.json entity.sensor.heat_request.state_attributes.card,
   the Yesterday figures' own short labels there too), so every
   viewer reads them in their own Home Assistant language; English is only the last resort. The band wears Home
   Assistant's theme colours (deep orange, blue, grey, the error colour) darkened until white words on it read at
   4.5:1 at least, in the light and the dark theme; the day strip and the gas line wear the same hues, a little
   darker on a light card so they stand out from it (3:1).
   1.4.1 (CONTRACT-1.4.1 §8, §9; HA-INSTELPANEEL-FASE2.nl.md chapter 4): the design tokens on the host (dark from
   hass.themes.darkMode, else the browser's colour scheme), the text sizes 22/17/15/13, 12 px corners, focus rings,
   Material Design Icons inline (no ha-icon); the house mode moves from a chip on the band to the first figure, large,
   with its one-line meaning (who is home in Automatic, the away temperature, the holiday's end, summer mode's sentence)
   and the next planned holiday under it, dates and times through Home Assistant's locale; a tap still opens the house
   mode. Under it the season hint of the select (HA-SUMMER) with one button that answers it. Yesterday's figures: a
   figure not measured shows "—" with "not measured" as its title. */
const PREFIX = 'component.emthera.entity.sensor.';
const CARD = 'heat_request.state_attributes.card.state.';
// What a failed call says: its message when that is a sentence (one of ours, in words); a bare code or Python text never.
const failedSentence = e => { const m = String(e?.message || '').trim(); return /\s/.test(m) && /[.!?]$/.test(m) ? m : ''; };
const TEXT = {title: 'Your house', heating: 'Heating', status_heating: 'Heating · water {flow} °C', status_heating_plain: 'Heating',
 heating_on: 'on · water {flow} °C', heating_on_plain: 'on', heating_off: 'off', request: 'Requested water temperature {flow} °C',
 no_request: 'No boiler request', lost_heat: 'The Hub no longer knows how warm it is in the house. In another room it is colder than 8 °C, so it keeps the boiler on a low setting.', lost_none: 'The Hub no longer knows how warm it is in the house. It is not asking the boiler for heat now, and your house can cool down.', wants: '{n} rooms want heat', wants_one: '1 room wants heat', hot_water: 'Hot water',
 taps: '{n} taps today', taps_one: '1 tap today', taps_none: 'no taps yet today', running: 'running now', gas_today: 'Gas from the boiler today',
 other_today: 'Other gas use today: {value} (for example a gas fire or hob)',
 week: 'Last 7 days: {values}', starts_today: 'Burner starts today', idle: 'Boiler resting', attention: 'Attention: {reason}',
 all_reasons: 'All reasons', mode: 'House mode: {mode}', today: 'Today', legend_heating: 'Heating', legend_hot_water: 'Hot water',
 legend_keep_warm: 'Keeping warm', legend_charging: 'Charging the tank', waiting: 'The Hub is not reporting.', now: 'now', warm: '{room} was warm', early: '{m} min early',
 late: '{m} min late', on_time: 'on time', degree_days: 'Cold outside (higher is colder)', per_day: 'On average {value} a day (last {n} days)',
 today_since: 'Today since midnight', burner: 'burner {n} %', code: 'code on the boiler {display_code}', water: 'water {t} °C',
 last_hour: '{n} in the last hour', would_ask: 'Hub would ask {flow} °C', no_wish: 'The Hub would not ask for heat', watching: 'The Hub is only watching: your own thermostat controls the boiler.', watching_none: 'The Hub does not control your boiler.', watching_not_yet: 'The Hub does not control your boiler yet.', watching_no_request: 'The Hub is not asking your boiler for heat now.',
 tap_open: 'Hot water: tap open', keeping_warm: 'Keeping hot water warm', gas_estimate: 'Gas from the boiler today (estimate)',
 no_warmup: 'no warm-up yesterday', late_hours: '{h} h {m} min late', early_hours: '{h} h {m} min early',
 not_warm: 'not warm within 3 h', yesterday_starts: 'Burner starts per hour of heating',
 yesterday_heating: 'Gas for heating (estimate)', within_late: 'on time ({m} min after)', within_early: 'on time ({m} min before)', warm_on_time: '{room}: warm on time', late_h: '{h} h late', early_h: '{h} h early'};
// H4 (1.4.14): the line while the Hub says a room is not getting warm enough (the rooms' Reason sensors).
const COLD = {en: {one: '{room} is not getting warm enough.', more: '{n} rooms are not getting warm enough.'},
 nl: {one: '{room} wordt niet warm genoeg.', more: '{n} ruimtes worden niet warm genoeg.'}};
// The card's own words (1.4.1), EN/NL: the house mode figure (the mode names are the select's translation, these
// the last resort; Summer and its sentence as the summer mode design §5) and "not measured" for a figure without a value.
const OWN = {
 en: {house_mode: 'House mode', auto_who: 'Who is home decides', home_means: 'Always the week programs',
  away_means: 'Every room at most {t} °C', away_plain: 'Every room at most the away temperature', holiday_until: 'Until {date}',
  summer_means: 'The heating stays off until you switch this off; hot water stays on and a room below 8 °C still asks for heat.',
  summer_means_watching: 'The rooms stay off until you switch this off.',
  no_answer: 'The boiler does not answer the Hub.',
  fault_no_heat: 'Your boiler has a fault and is not heating your home now.', fault_means: 'Code {display}: {meaning}',
  halted: 'The Hub has stopped controlling. It asks your boiler for no heat now.', halted_idle: 'The Hub does not control.',
  halted_burns: 'The Hub does not control. The boiler burns at {n}\u00a0%: the Hub does not ask for that.',
  low_waits: 'The Hub is waiting for your confirmation, and a room is below 8 °C. So it does run the boiler on a low setting.',
  next_holiday: 'Next holiday: {from} – {until}', not_measured: 'not measured',
  summer_on: 'Five days above 17 °C outside on average. Switch summer mode on?', summer_off: 'It is getting colder. Switch summer mode off?',
  switch_on: 'Switch summer mode on', switch_off: 'Switch summer mode off', mode_failed: 'The house mode could not be set: {reason}', mode_failed_plain: 'The house mode could not be set. Try again.',
  gas_rough: 'Gas from the boiler today (rough estimate)', gas_rough_yesterday: 'Gas for heating (rough estimate)', gas_about: 'about {value}',
  modes: {auto: 'Automatic', home: 'At home', away: 'Away', holiday: 'Holiday', summer: 'Summer mode'}},
 nl: {house_mode: 'Huismodus', auto_who: 'Wie er thuis is beslist', home_means: 'Altijd de weekprogramma\u2019s',
  away_means: 'Elke ruimte hoogstens {t} °C', away_plain: 'Elke ruimte hoogstens de afwezigheidstemperatuur', holiday_until: 'Tot {date}',
  summer_means: 'De verwarming staat uit tot je dit uitzet; warm water blijft aan en een ruimte onder 8 °C vraagt nog steeds warmte.',
  summer_means_watching: 'De ruimtes blijven uit tot je dit uitzet.',
  no_answer: 'De ketel antwoordt de Hub niet.',
  fault_no_heat: 'Je ketel staat in storing en verwarmt je huis nu niet.', fault_means: 'Code {display}: {meaning}',
  halted: 'De Hub is gestopt met regelen. Hij vraagt je ketel nu geen warmte.', halted_idle: 'De Hub regelt niet.',
  halted_burns: 'De Hub regelt niet. De ketel brandt op {n}\u00a0%: dat vraagt de Hub niet.',
  low_waits: 'De Hub wacht op je bevestiging en een ruimte is onder 8 °C. Daarom laat hij de ketel wel op een lage stand stoken.',
  next_holiday: 'Volgende vakantie: {from} – {until}', not_measured: 'niet gemeten',
  summer_on: 'Al vijf dagen gemiddeld boven 17 °C buiten. Zomerstand aanzetten?', summer_off: 'Het wordt kouder. Zomerstand uitzetten?',
  switch_on: 'Zomerstand aanzetten', switch_off: 'Zomerstand uitzetten', mode_failed: 'De huismodus kon niet worden ingesteld: {reason}', mode_failed_plain: 'De huismodus kon niet worden ingesteld. Probeer het opnieuw.',
  gas_rough: 'Gas van de ketel vandaag (ruwe schatting)', gas_rough_yesterday: 'Gas voor verwarming (ruwe schatting)', gas_about: 'ongeveer {value}',
  modes: {auto: 'Automatisch', home: 'Thuis', away: 'Afwezig', holiday: 'Vakantie', summer: 'Zomerstand'}}};
const MODE_ICON = {auto: 'mdi:home-account', home: 'mdi:home-account', away: 'mdi:home-export-outline', holiday: 'mdi:home-export-outline',
 summer: 'mdi:white-balance-sunny'};
// The warm-on-time sensor's value for a room that did not get warm within 3 hours (the firmware's ArrivalLearner cap).
const NOT_WARM_MIN = 180;
// "On time" is the owner's fixed margin: from 20 minutes early up to and including 10 minutes late. The one place for the cards
// (learning-room-card.js imports this module and reads it); const.py ON_TIME_* is its twin for the words Python writes.
window.emtheraOnTime = minutes => minutes >= -20 && minutes <= 10;
const DASH = '—';  // a figure not known yet: the same in every language
const NBSP = '\u00a0';
// What the boiler does (boiler_activity, heating_link.BOILER_ACTIVITIES): the kind in the strip and the status tone.
// A tank's charge is its own kind (1.4.2, review R142 F7): before, the legend called it "Keeping warm".
const KIND = {heating: 'heat', tapping: 'water', hot_water: 'water', keep_warm: 'keep', charging: 'charge', idle: 'rest'};
const RUNNING = new Set(['tapping', 'hot_water']);  // a tap runs (not "charging": the tank is heated)
const ICON = {heat: 'mdi:fire', water: 'mdi:faucet', keep: 'mdi:water-thermometer', charge: 'mdi:water-thermometer', rest: 'mdi:water-boiler',
 error: 'mdi:alert-circle-outline', wait: 'mdi:timer-sand'};
const LEGEND = [['heat', 'legend_heating'], ['water', 'legend_hot_water'], ['keep', 'legend_keep_warm'], ['charge', 'legend_charging']];
// The legend of the day strip: heating and hot water always; keeping warm on a boiler without a tank; charging the tank
// with a tank (the activity's hot_water_tank) or on a day that has a charge.
const legendFor = (tank, kinds) => LEGEND.filter(([kind]) => kind === 'heat' || kind === 'water'
 || (kind === 'keep' ? !tank : tank || kinds.has('charge')));
const ACTIVITY_EN = {idle: 'Idle', heating: 'Heating', tapping: 'Tapping', keep_warm: 'Keeping warm', charging: 'Charging the tank',
 hot_water: 'Hot water'};
// Material Design Icons (v7.4.47, Apache 2.0), inline: the test environment has no ha-icon and neither needs one.
const ICON_PATHS = {
 'fire': 'M17.66 11.2C17.43 10.9 17.15 10.64 16.89 10.38C16.22 9.78 15.46 9.35 14.82 8.72C13.33 7.26 13 4.85 13.95 3C13 3.23 12.17 3.75 11.46 4.32C8.87 6.4 7.85 10.07 9.07 13.22C9.11 13.32 9.15 13.42 9.15 13.55C9.15 13.77 9 13.97 8.8 14.05C8.57 14.15 8.33 14.09 8.14 13.93C8.08 13.88 8.04 13.83 8 13.76C6.87 12.33 6.69 10.28 7.45 8.64C5.78 10 4.87 12.3 5 14.47C5.06 14.97 5.12 15.47 5.29 15.97C5.43 16.57 5.7 17.17 6 17.7C7.08 19.43 8.95 20.67 10.96 20.92C13.1 21.19 15.39 20.8 17.03 19.32C18.86 17.66 19.5 15 18.56 12.72L18.43 12.46C18.22 12 17.66 11.2 17.66 11.2M14.5 17.5C14.22 17.74 13.76 18 13.4 18.1C12.28 18.5 11.16 17.94 10.5 17.28C11.69 17 12.4 16.12 12.61 15.23C12.78 14.43 12.46 13.77 12.33 13C12.21 12.26 12.23 11.63 12.5 10.94C12.69 11.32 12.89 11.7 13.13 12C13.9 13 15.11 13.44 15.37 14.8C15.41 14.94 15.43 15.08 15.43 15.23C15.46 16.05 15.1 16.95 14.5 17.5H14.5Z',
 'faucet': 'M19 14V16H16V14.28L19 14M19 13C19 11.9 18 11 16.8 11H10V10H5V21H10V13.91L19 13M5 9H10V7L15.36 5.21C15.74 5.09 16 4.73 16 4.33C16 3.68 15.36 3.23 14.75 3.45L5 7V9Z',
 'water-thermometer': 'M19 5C17.89 5 17 5.89 17 7V13.76C16.36 14.33 16 15.15 16 16C16 17.66 17.34 19 19 19S22 17.66 22 16C22 15.15 21.64 14.33 21 13.77V7C21 5.89 20.11 5 19 5M19 6C19.55 6 20 6.45 20 7V8H18V7C18 6.45 18.45 6 19 6M8 20C4.69 20 2 17.31 2 14C2 10 8 3.25 8 3.25S14 10 14 14C14 17.31 11.31 20 8 20Z',
 'water-boiler': 'M8 2C6.89 2 6 2.89 6 4V16C6 17.11 6.89 18 8 18H9V20H6V22H9C10.11 22 11 21.11 11 20V18H13V20C13 21.11 13.89 22 15 22H18V20H15V18H16C17.11 18 18 17.11 18 16V4C18 2.89 17.11 2 16 2H8M12 4.97A2 2 0 0 1 14 6.97A2 2 0 0 1 12 8.97A2 2 0 0 1 10 6.97A2 2 0 0 1 12 4.97M10 14.5H14V16H10V14.5Z',
 'alert-circle-outline': 'M11,15H13V17H11V15M11,7H13V13H11V7M12,2C6.47,2 2,6.5 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4A8,8 0 0,1 20,12A8,8 0 0,1 12,20Z',
 'timer-sand': 'M6,2H18V8H18V8L14,12L18,16V16H18V22H6V16H6V16L10,12L6,8V8H6V2M16,16.5L12,12.5L8,16.5V20H16V16.5M12,11.5L16,7.5V4H8V7.5L12,11.5M10,6H14V6.75L12,8.75L10,6.75V6Z',
 'chevron-right': 'M8.59,16.58L13.17,12L8.59,7.41L10,6L16,12L10,18L8.59,16.58Z',
 'window-open-variant': 'M21 20V2H3V20H1V23H23V20M19 4V11H17V4M5 4H7V11H5M5 20V13H7V20M9 20V4H15V20M17 20V13H19V20Z',
 'door-open': 'M12,3C10.89,3 10,3.89 10,5H3V19H2V21H22V19H21V5C21,3.89 20.11,3 19,3H12M12,5H19V19H12V5M5,11H7V13H5V11Z',
 'account-check': 'M21.1,12.5L22.5,13.91L15.97,20.5L12.5,17L13.9,15.59L15.97,17.67L21.1,12.5M10,17L13,20H3V18C3,15.79 6.58,14 11,14L12.89,14.11L10,17M11,4A4,4 0 0,1 15,8A4,4 0 0,1 11,12A4,4 0 0,1 7,8A4,4 0 0,1 11,4Z',
 'account-off-outline': 'M2.75,7L4.03,5.75L13.26,15L20,21.72L18.73,23L15.73,20H4V17C4,15.14 6.61,13.92 9.09,13.36L2.75,7M20,17V19.18L18.1,17.28V17C18.1,16.74 17.6,16.35 16.8,16L14,13.18C16.71,13.63 20,14.91 20,17M5.9,17V18.1H13.83L10.72,15C8.19,15.3 5.9,16.45 5.9,17M12,4A4,4 0 0,1 16,8C16,9.95 14.6,11.58 12.75,11.93L8.07,7.25C8.42,5.4 10.05,4 12,4M12,6A2,2 0 0,0 10,8A2,2 0 0,0 12,10A2,2 0 0,0 14,8A2,2 0 0,0 12,6Z',
 'home-account': 'M12,3L2,12H5V20H19V12H22L12,3M12,8.75A2.25,2.25 0 0,1 14.25,11A2.25,2.25 0 0,1 12,13.25A2.25,2.25 0 0,1 9.75,11A2.25,2.25 0 0,1 12,8.75M12,15C13.5,15 16.5,15.75 16.5,17.25V18H7.5V17.25C7.5,15.75 10.5,15 12,15Z',
 'home-export-outline': 'M24 13L20 17V14H11V12H20V9L24 13M4 20V12H1L11 3L18 9.3V10H15.79L11 5.69L6 10.19V18H16V16H18V20H4Z',
 'white-balance-sunny': 'M3.55 19.09L4.96 20.5L6.76 18.71L5.34 17.29M12 6C8.69 6 6 8.69 6 12S8.69 18 12 18 18 15.31 18 12C18 8.68 15.31 6 12 6M20 13H23V11H20M17.24 18.71L19.04 20.5L20.45 19.09L18.66 17.29M20.45 5L19.04 3.6L17.24 5.39L18.66 6.81M13 1H11V4H13M6.76 5.39L4.96 3.6L3.55 5L5.34 6.81L6.76 5.39M1 13H4V11H1M13 20H11V23H13'};
const HISTORY_MS = 5 * 60000, STATS_MS = 10 * 60000, TICK_MS = 60000, DAY_MS = 86400000, PENDING_MS = 2 * 60000;

// The house card, as the sketch: on a phone 12 px labels, 30 px bold numbers with 18 px muted units, 12 px muted lines
// under them; from 720 px of card 13 px and 34 px with more room. 1 px lines between the figures are shadows that the
// grid's edge cuts off, so they never double at the card's border. Colours: the theme's (deep orange, blue, grey, the
// error colour); the band darker until white reads at 4.5:1, the strip and the gas line a little darker on a light
// card (3:1 against it), the theme's own on a dark one.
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
ha-card{display:block;overflow:hidden;border-radius:var(--ot-radius);color:var(--ot-fg);
--oth-surface:var(--ha-card-background,var(--card-background-color,#fff));--oth-muted:var(--secondary-text-color,#6b6b6b);
--oth-line:var(--divider-color,rgba(127,127,127,.22));--oth-track:color-mix(in srgb,var(--primary-text-color,#212121) 8%,var(--oth-surface));
--heat:var(--deep-orange-color,#ff6f22);--water:var(--blue-color,#2196f3);--grey:var(--grey-color,#9e9e9e);
--error:var(--error-color,#db4437);--info:var(--info-color,#039be5);--warn:var(--warning-color,#ffa600);--ok:var(--success-color,#43a047);
--away:var(--state-climate-cool-color,#2b9af9);--off:var(--disabled-text-color,#9e9e9e);
--band-heat:color-mix(in srgb,var(--heat) 75%,#000);--band-water:color-mix(in srgb,var(--water) 78%,#000);
--band-rest:color-mix(in srgb,var(--grey) 72%,#000);--band-error:color-mix(in srgb,var(--error) 88%,#000);
--mark-heat:color-mix(in srgb,var(--heat) 85%,#000);--mark-water:color-mix(in srgb,var(--water) 85%,#000);
--mark-keep:color-mix(in srgb,var(--mark-water) 50%,var(--oth-surface))}
ha-card.dark{--mark-heat:var(--heat);--mark-water:var(--water);--mark-keep:color-mix(in srgb,var(--water) 45%,#fff)}
.wrap{container:house/inline-size}
p{margin:0}
.ic{display:flex;flex:none;width:var(--ic,24px);height:var(--ic,24px)}.ic svg{display:block;width:100%;height:100%}
.tone-heat{--tone:var(--heat);--band:var(--band-heat)}.tone-water,.tone-keep,.tone-charge{--tone:var(--water);--band:var(--band-water)}
.tone-rest,.tone-wait{--tone:var(--grey);--band:var(--band-rest)}.tone-error{--tone:var(--error);--band:var(--band-error)}
[data-focus]:focus{outline:none}[data-focus]:focus-visible{outline:2px solid var(--ot-accent);outline-offset:-3px}
.status{display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px;padding:12px 16px;background:var(--band);color:#fff}
.main{display:flex;align-items:center;gap:10px;flex:1 1 0;min-width:min(100%,200px);border-radius:6px}
.main>.ic{color:#fff}.words{flex:1 1 auto;min-width:0}
.line{font-size:var(--ot-text-l);font-weight:500;line-height:var(--ot-line-l);overflow-wrap:anywhere}
.sub{margin-top:1px;font-size:var(--ot-text-s);line-height:var(--ot-line-s);overflow-wrap:anywhere}
.main[role=link]{cursor:pointer}.main[role=link]:hover .line{text-decoration:underline}
.go{--ic:20px;color:#fff}
.boiler{order:1;flex:1 1 100%;margin:-4px 0 0 34px;font-size:var(--ot-text-s);line-height:var(--ot-line-s);color:#fff;overflow-wrap:anywhere}
.status [data-focus]:focus-visible{outline:2px solid #fff;outline-offset:2px}
.cold{display:flex;align-items:center;gap:10px;width:100%;min-height:var(--ot-touch);box-sizing:border-box;padding:8px 16px;border:0;border-bottom:1px solid var(--oth-line);
background:var(--ot-attention-fill);color:var(--ot-attention-ink);font:inherit;font-size:var(--ot-text-m);line-height:var(--ot-line-m);font-weight:500;text-align:left;cursor:pointer}
.cold span:nth-child(2){flex:1 1 auto;min-width:0;overflow-wrap:anywhere}.cold .ic{--ic:20px}
.reasons{padding:8px 16px 10px;border-bottom:1px solid var(--oth-line)}
.reasons ol{margin:2px 0 0;padding-left:20px}.reasons li p{margin:0 0 4px}
.reasons summary{cursor:pointer;font-size:var(--ot-text-m);font-weight:500;padding:11px 0;line-height:22px;min-height:22px}
.reasons ul{margin:4px 0 0;padding-left:20px}.reasons li{margin:0 0 4px;font-size:var(--ot-text-m);line-height:var(--ot-line-m);overflow-wrap:anywhere;white-space:pre-line}
.reasons [data-focus]:focus-visible{outline-offset:2px}
.figures{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));overflow:hidden}
.figure{display:flex;flex-direction:column;min-width:0;padding:14px 16px 12px;box-shadow:1px 0 0 var(--oth-line),0 1px 0 var(--oth-line)}
.figure.top{padding-top:16px}.p2{grid-column:span 2}
.label{display:flex;align-items:center;gap:6px;font-size:14px;line-height:18px;color:var(--oth-muted);overflow-wrap:anywhere}
.value{font-size:18px;line-height:1.05;overflow-wrap:anywhere}
.value .num{font-size:30px;font-weight:700}.value .unit{font-weight:400;color:var(--oth-muted)}
.value.words{margin-top:4px;font-weight:600;line-height:1.3;text-wrap:balance}
.value.unknown{font-size:30px;color:var(--oth-muted)}
.value.mode{display:flex;align-items:center;gap:8px;margin-top:4px;font-size:var(--ot-text-xl);line-height:var(--ot-line-xl);font-weight:500}.value.mode .ic{color:var(--ot-rest-ink)}.value.mode [data-name]{min-width:0;overflow-wrap:anywhere}
.note{margin-top:4px;font-size:var(--ot-text-s);line-height:var(--ot-line-s);color:var(--oth-muted);overflow-wrap:anywhere;text-wrap:pretty}
.wrap>.note{margin:0;padding:8px 16px}
.house{display:flex;flex-wrap:wrap;align-items:flex-end;gap:4px 24px;padding:12px 16px;border-bottom:1px solid var(--oth-line);cursor:pointer}
.house-mode{flex:0 1 auto;min-width:0}.house-notes{flex:1 1 260px;min-width:0;padding-bottom:3px}.house-notes .note:first-child{margin-top:0}
.hint{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;padding:8px 16px;border-bottom:1px solid var(--oth-line);
background:var(--ot-rest-fill)}.hint>.ic{color:var(--ot-rest-ink)}
.hint-words{flex:1 1 200px;min-width:0;font-size:var(--ot-text-m);line-height:var(--ot-line-m);overflow-wrap:anywhere}
.hint-act{margin-left:auto;min-height:var(--ot-touch);padding:0 12px;border:0;border-radius:var(--ot-radius);background:none;font:inherit;
font-size:var(--ot-text-m);font-weight:500;cursor:pointer;color:var(--ot-link);transition:background-color var(--ot-motion)}
.hint-act:hover:not(:disabled){background:color-mix(in srgb,var(--ot-accent) 10%,transparent)}.hint-act:disabled{cursor:default;opacity:.6}
.hint-act:focus-visible{outline:2px solid var(--ot-accent);outline-offset:-2px}
.hint-error{flex:1 1 100%;font-size:var(--ot-text-s);line-height:var(--ot-line-s);color:var(--ot-attention-ink)}
.house{cursor:pointer}
.running{display:flex;align-items:center;gap:6px}.running::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--mark-water);flex:none}
.trend{display:flex;flex-wrap:wrap;align-items:flex-end;gap:4px 10px}.trend .value{flex:none}
.spark{display:block;flex:1 1 56px;min-width:56px;max-width:84px;height:auto;overflow:visible;margin-bottom:2px}
.spark path{fill:none;stroke:var(--mark-heat);stroke-width:2;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}
.spark path.partial{stroke-opacity:.45}.spark circle{fill:var(--mark-heat)}
.today{display:grid;grid-template-columns:minmax(0,1fr);grid-template-areas:"title" "strip" "ticks" "legend";padding:10px 16px 14px;
border-top:1px solid var(--oth-line)}
.today-title{grid-area:title;margin-bottom:6px;font-size:14px;line-height:18px;color:var(--oth-muted)}
.legend{grid-area:legend;display:flex;flex-wrap:wrap;gap:2px 12px;margin:6px 0 0;padding:0;list-style:none;font-size:14px;color:var(--oth-muted)}
.legend li{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}.legend i{width:8px;height:8px;border-radius:50%;flex:none}
.legend .heat{background:var(--mark-heat)}.legend .water{background:var(--mark-water)}.legend .keep,.legend .charge{background:var(--mark-keep)}
.strip{grid-area:strip;position:relative;height:10px;margin:4px 0}
.strip::before{content:"";position:absolute;inset:0;border-radius:5px;background:var(--oth-track);opacity:.55}
.seg{position:absolute;top:0;bottom:0;min-width:2px;background:var(--oth-track)}
.seg.first{border-radius:5px 0 0 5px}.seg.last{border-radius:0 5px 5px 0}.seg.first.last{border-radius:5px}
.seg.heat,.seg.water,.seg.keep,.seg.charge{z-index:1;min-width:6px}
.seg.heat::after,.seg.water::after,.seg.keep::after,.seg.charge::after{content:"";position:absolute;inset:0;border-radius:5px;background:var(--fill)}
.seg.heat{--fill:var(--mark-heat)}.seg.water{--fill:var(--mark-water)}.seg.keep,.seg.charge{--fill:var(--mark-keep)}.seg.gap::after{left:2px}
.ticks{grid-area:ticks;position:relative;height:18px;margin-top:2px;font-size:14px;line-height:18px;color:var(--oth-muted);font-variant-numeric:tabular-nums}
.ticks span{position:absolute;top:0;transform:translateX(-50%);white-space:nowrap}.ticks span:first-child,.ticks .now.start{transform:none}
.ticks .now.end{transform:translateX(-100%)}
@container house (max-width:340px){.main{flex-basis:100%}.status{padding:12px}.figure,.figure.top{padding-left:12px;padding-right:12px}.today{padding:10px 12px 12px}
.reasons{padding:8px 12px 10px}.house{padding:12px}.wrap>.note{padding-left:12px;padding-right:12px}}
@container house (min-width:720px){.status{gap:8px 12px;padding:14px 22px}.main{gap:12px}
.boiler{order:0;flex:0 1 auto;margin:0 0 0 auto;text-align:right}
.figures{grid-template-columns:repeat(var(--n,4),minmax(0,1fr))}.p2{grid-column:auto}.figure,.figure.top{padding:20px 22px}
.note{margin-top:6px}.wrap>.note{padding:8px 22px}.house{padding:14px 22px}.value .num,.value.unknown{font-size:34px}
.trend{gap:4px 12px}.spark{flex:1 1 64px;min-width:64px;max-width:110px}.reasons{padding:8px 22px 10px}
.today{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"title legend" "strip strip" "ticks ticks";padding:10px 22px 16px}
.legend{margin:0 0 6px;justify-content:flex-end}}`;

// Yesterday in figures, as the sketch (Leren): two by two, a 12 px muted label over a 22 px bold value, the values of a
// row on one line (a label of two lines stands higher); 13 px and more room from 420 px of card.
const YESTERDAY_STYLE = `:host{display:block;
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
ha-card{display:block;border-radius:var(--ot-radius);color:var(--ot-fg);--oth-muted:var(--ot-fg-2)}
.wrap{container:yesterday/inline-size}
p{margin:0}
.figures{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;padding:14px 16px}
.figure{display:flex;flex-direction:column;justify-content:flex-end;min-width:0;border-radius:6px}.p2{grid-column:span 2}
.label{font-size:14px;line-height:18px;color:var(--oth-muted);overflow-wrap:anywhere}
.value{font-size:var(--ot-text-xl);font-weight:700;line-height:var(--ot-line-xl);overflow-wrap:anywhere}.value.unknown{font-weight:400;color:var(--oth-muted)}
[role=button]{cursor:pointer}[data-focus]:focus{outline:none}
[data-focus]:focus-visible{outline:2px solid var(--ot-accent);outline-offset:2px}
@container yesterday (min-width:420px){.figures{gap:16px 24px;padding:16px}}`;

const locale = hass => hass?.locale?.language || hass?.language || 'en';
const lang = hass => /^nl\b/.test(locale(hass)) ? 'nl' : 'en';
// Dark: Home Assistant's theme when it says so, else the browser's colour scheme (CONTRACT-1.4.1 §8).
const darkOf = hass => {
 if (typeof hass?.themes?.darkMode === 'boolean') return hass.themes.darkMode;
 try { return window.matchMedia('(prefers-color-scheme: dark)').matches; } catch (e) { return false; }
};
const theme = (host, hass) => { if (darkOf(hass)) host.setAttribute('data-theme', 'dark'); else host.removeAttribute('data-theme'); };
// The viewer's 12/24-hour choice in Home Assistant (profile → time format); else the language's.
const hour12 = hass => {
 const chosen = ({'12': true, '24': false})[hass?.locale?.time_format];
 if (chosen !== undefined) return chosen;
 try { return /h1[12]/.test(new Intl.DateTimeFormat(locale(hass), {hour: 'numeric'}).resolvedOptions().hourCycle); } catch (e) { return false; }
};
/* clock: begin. One clock for the OpenThermostat cards (the same text in house-card.js and room-status-card.js, checked
   by test_room_overview.py): Home Assistant's time zone (the house's, where the E32 and its program live), the viewer's
   12/24-hour choice (a 12-hour clock without a leading zero: "5:00 PM"); a moment today as its time, the day before or
   after as "yesterday 14:05" / "tomorrow 14:30" in the viewer's language, further away with its date ("Sat 14 Nov,
   14:30"): a weekday alone is ambiguous after six days, and a holiday can end months ahead. */
const clockLocale = hass => hass?.locale?.language || hass?.language || 'en';
const clockZone = hass => {
 const zone = hass?.config?.time_zone;
 if (typeof zone !== 'string' || !zone) return undefined;
 try { new Intl.DateTimeFormat('en', {timeZone: zone}); return zone; } catch (e) { return undefined; }
};
const clockHour12 = hass => {
 const chosen = ({'12': true, '24': false})[hass?.locale?.time_format];
 if (chosen !== undefined) return chosen;
 try { return /h1[12]/.test(new Intl.DateTimeFormat(clockLocale(hass), {hour: 'numeric'}).resolvedOptions().hourCycle); } catch (e) { return false; }
};
const clockOptions = hass => {
 const hour12 = clockHour12(hass);
 return {hour: hour12 ? 'numeric' : '2-digit', minute: '2-digit', hour12, timeZone: clockZone(hass)};
};
// The time of day of ms ("14:30", "2:30 PM").
const clockTime = (hass, ms) => {
 try { return new Date(ms).toLocaleTimeString(clockLocale(hass), clockOptions(hass)); } catch (e) { return new Date(ms).toISOString().slice(11, 16); }
};
// The day number of ms in the house's zone (days since 1970), to compare calendar days.
const clockDay = (hass, ms) => {
 try {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', {timeZone: clockZone(hass), year: 'numeric', month: 'numeric', day: 'numeric'})
   .formatToParts(new Date(ms)).map(({type, value}) => [type, Number(value)]));
  return Math.round(Date.UTC(p.year, p.month - 1, p.day) / 86400000);
 } catch (e) { return Math.floor(ms / 86400000); }
};
// A moment (an ISO text or ms) for a sentence: "14:30", "tomorrow 14:30", "Sat 14 Nov, 14:30"; '' when not a time.
const clockMoment = (hass, value, now = Date.now()) => {
 const ms = typeof value === 'number' ? value : typeof value === 'string' ? Date.parse(value) : NaN;
 if (!Number.isFinite(ms)) return '';
 const days = clockDay(hass, ms) - clockDay(hass, now), time = clockTime(hass, ms);
 if (days === 0) return time;
 if (Math.abs(days) === 1) {
  try {
   // "tomorrow" in the card's own language (English for a language it has no words for), as the sentence around it.
   const word = new Intl.RelativeTimeFormat(lang(hass), {numeric: 'auto'}).format(days, 'day');
   return word + ' ' + time;
  } catch (e) { /* older browser */ }
 }
 try { return new Date(ms).toLocaleString(clockLocale(hass), {weekday: 'short', day: 'numeric', month: 'short', ...clockOptions(hass)}); }
 catch (e) { return new Date(ms).toISOString().slice(0, 16).replace('T', ' '); }
};
/* clock: end */
const finite = value => typeof value === 'number' && Number.isFinite(value);
const numeric = value => { const n = typeof value === 'string' && value.trim() !== '' ? Number(value) : value; return finite(n) ? n : null; };
// A figure and its unit stay on one line ("41 °C" is never cut into "41" and "°C" on a phone).
const together = text => typeof text === 'string' ? text.replace(/ (°C|m³|kWh|%)/g, NBSP + '$1') : text;
const known = st => !!st && typeof st.state === 'string' && !['unknown', 'unavailable', ''].includes(st.state);
const entityId = value => typeof value === 'string' && value.includes('.') ? value : undefined;
const SVG = 'http://www.w3.org/2000/svg';
const make = (tag, attrs = {}, text) => {
 const e = tag.startsWith('svg:') ? document.createElementNS(SVG, tag.slice(4)) : document.createElement(tag);
 for (const [k, v] of Object.entries(attrs)) if (v !== null && v !== undefined && v !== false) e.setAttribute(k, v);
 if (text !== undefined) e.textContent = text;
 return e;
};
// An icon as inline SVG in a box that carries its name (data-icon) and, where it means something, its words.
const icon = (name, attrs = {}) => {
 const box = make('span', {...attrs, class: 'ic' + (attrs.class ? ' ' + attrs.class : ''), 'data-icon': name});
 const svg = make('svg:svg', {viewBox: '0 0 24 24', 'aria-hidden': 'true', focusable: 'false'});
 svg.append(make('svg:path', {d: ICON_PATHS[name.replace('mdi:', '')], fill: 'currentColor'}));
 box.append(svg);
 return box;
};
// A figure's value: its number large, the words and the unit around it small and muted ("3 taps today",
// "2.0 m³"); words without the number ("off", "no taps yet today") a size smaller; "—" while it is not known.
const valueOf = (text, num) => {
 const value = make('p', {class: 'value'});
 if (text === null) { value.classList.add('unknown'); value.textContent = DASH; return value; }
 const at = typeof num === 'string' && num ? text.indexOf(num) : -1;
 if (at < 0) { value.classList.add('words'); value.textContent = text; return value; }
 if (at > 0) value.append(make('span', {class: 'unit'}, text.slice(0, at)));
 value.append(make('span', {class: 'num'}, num));
 if (at + num.length < text.length) value.append(make('span', {class: 'unit'}, text.slice(at + num.length)));
 return value;
};

/* The house's day in its own time zone (Intl only; no library). zone: an IANA name, or undefined for the browser's. */
const formats = new Map();
const parts = (ms, timeZone) => {
 const key = timeZone || '';
 if (!formats.has(key)) formats.set(key, new Intl.DateTimeFormat('en-US', {timeZone, hourCycle: 'h23', year: 'numeric', month: 'numeric',
  day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric'}));
 const out = {};
 for (const {type, value} of formats.get(key).formatToParts(new Date(ms))) out[type] = Number(value);
 return out;
};
// Minutes the zone is ahead of UTC at instant ms.
const offset = (ms, timeZone) => {
 const p = parts(ms, timeZone);
 return (Date.UTC(p.year, p.month - 1, p.day, p.hour % 24, p.minute, p.second) - Math.floor(ms / 1000) * 1000) / 60000;
};
// The instant of the wall-clock time y-m-d h:00 in the zone (again with the offset found: a clock change between).
const wallTime = (y, m, d, h, timeZone) => {
 const guess = Date.UTC(y, m, d, h);
 return guess - offset(guess - offset(guess, timeZone) * 60000, timeZone) * 60000;
};
// The local midnight of the day of instant ms, `days` later (−6: six days before, 1: the next midnight).
const midnight = (ms, timeZone, days = 0) => {
 const p = parts(ms, timeZone);
 return wallTime(p.year, p.month - 1, p.day + days, 0, timeZone);
};
const houseZone = hass => {
 const zone = hass?.config?.time_zone;
 if (typeof zone !== 'string' || !zone) return undefined;
 try { parts(0, zone); return zone; } catch (e) { return undefined; }
};

// Home Assistant's history of one entity, as [{s: state, t: ms}] by time ("lc"/"lu" in seconds, or ISO texts).
const changes = rows => (Array.isArray(rows) ? rows : []).map(row => {
 const seconds = numeric(row?.lc) ?? numeric(row?.lu);
 const t = seconds !== null ? seconds * 1000 : Date.parse(row?.last_changed ?? row?.last_updated);
 return {s: row?.s ?? row?.state, t};
}).filter(c => typeof c.s === 'string' && Number.isFinite(c.t)).sort((a, b) => a.t - b.t);

// The day so far as runs of one kind: [{kind, start, end}], same kinds merged; '' for a time without a known state.
function runs(list, start, now) {
 const out = [];
 list.forEach((c, i) => {
  const from = Math.max(start, c.t), to = Math.min(now, i + 1 < list.length ? list[i + 1].t : now);
  if (to <= from) return;
  const kind = KIND[c.s] || '', last = out[out.length - 1];
  if (last && last.kind === kind && last.end >= from) last.end = to;
  else out.push({kind, start: from, end: to});
 });
 return out;
}

// The last 7 days as a line beside today's gas, as the sketch (84 × 30 on a phone, drawn larger on a wide card):
// points [{i: 0..6, v}] (6: today), scaled to their own range (the shape is the point). Today is a day still running:
// the step to it is drawn lighter, its dot solid. A 2 px line, the end dot r = 3.
function sparkline(points, label) {
 const W = 84, H = 30, PX = 4, PY = 5, values = points.map(p => p.v), low = Math.min(...values), high = Math.max(...values);
 const x = i => PX + i * (W - 2 * PX) / 6, y = v => high > low ? H - PY - (v - low) / (high - low) * (H - 2 * PY) : H / 2;
 const svg = make('svg:svg', {class: 'spark', width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': label});
 svg.append(make('svg:title', {}, label));
 const at = p => x(p.i).toFixed(1) + ',' + y(p.v).toFixed(1), last = points[points.length - 1];
 const done = points.filter(p => p.i < 6);
 let d = '';
 done.forEach((p, k) => { d += (k && p.i === done[k - 1].i + 1 ? 'L' : 'M') + at(p); });
 if (d) svg.append(make('svg:path', {d, 'data-days': done.length}));
 const before = done[done.length - 1];
 if (last.i === 6 && before?.i === 5) svg.append(make('svg:path', {class: 'partial', d: 'M' + at(before) + 'L' + at(last)}));
 svg.append(make('svg:circle', {cx: x(last.i).toFixed(1), cy: y(last.v).toFixed(1), r: 3}));
 return svg;
}

// What both cards share: Home Assistant's states, the integration's words and the viewer's number format.
class OpenThermostatCard extends HTMLElement {
 st(id) { return id ? this._hass?.states?.[id] || null : null; }
 // A text of the cards (strings.json …heat_request.state_attributes.card), its {placeholders} filled; English as the last resort.
 t(key, values = {}) {
  let text = '';
  try { text = this._hass?.localize?.(PREFIX + CARD + key, values) || ''; } catch (e) { text = ''; }
  return together(typeof text === 'string' && text ? text : TEXT[key].replace(/\{(\w+)\}/g, (all, k) => k in values ? values[k] : all));
 }
 own(key, values = {}) {
  return together((OWN[lang(this._hass)][key] ?? OWN.en[key]).replace(/\{(\w+)\}/g, (all, k) => k in values ? values[k] : all));
 }
 word(key, values) {
  try { const text = this._hass?.localize?.(PREFIX + key, values); return typeof text === 'string' ? text : ''; } catch (e) { return ''; }
 }
 // A state in Home Assistant's own words (a select's option, the boiler activity, a reason).
 stateText(st, state = st?.state) {
  try { const text = this._hass?.formatEntityState?.(st, state); if (typeof text === 'string' && text) return text; } catch (e) { /* older frontend */ }
  return state;
 }
 number(value, digits = 0) {
  return value.toLocaleString(locale(this._hass), {minimumFractionDigits: digits, maximumFractionDigits: digits}).replace('-', '−');
 }
 moreInfo(entityId) { this.dispatchEvent(new CustomEvent('hass-more-info', {bubbles: true, composed: true, detail: {entityId}})); }
 // One figure: its label, its value (number large) and what follows under it.
 figure(key, label, text, num, extra) {
  const box = make('div', {class: 'figure', 'data-figure': key});
  box.append(make('p', {class: 'label'}, label), valueOf(text, num));
  if (extra) box.append(extra);
  return box;
 }
}

class OpenThermostatHouse extends OpenThermostatCard {
 constructor() {
  super(); this.attachShadow({mode: 'open'});
  this._key = null; this._gen = 0; this._timer = null; this._open = false; this._resize = null;
  this.reset();
 }
 reset() {
  this._history = null; this._live = []; this._stats = null; this._changed = false; this._seen = undefined; this._seenAt = undefined;
  this._fetched = {history: 0, day: null, stats: 0, statsDay: null}; this._pending = {history: 0, stats: 0};
 }
 setConfig(config) {
  const id = entityId;
  if (!config || !(id(config.request) || id(config.activity)))
   throw new Error('This card needs the "Requested water temperature" or "Boiler activity" sensor of Emthera (request: sensor.…, activity: sensor.…); the Emthera dashboard adds it for you.');
  const gas = (Array.isArray(config.gas) ? config.gas : [config.gas]).filter(id);
  this._config = {request: id(config.request), activity: id(config.activity), heating: id(config.heating), flow: id(config.flow),
   hot_water: id(config.hot_water), taps: id(config.taps), gas, starts: id(config.starts), mode: id(config.mode),
   problem: id(config.problem), modulation: id(config.modulation), code: id(config.code), dhw: id(config.dhw),
   starts_hour: id(config.starts_hour), source: id(config.source), fault: id(config.fault),
   cold: (Array.isArray(config.not_warm?.rooms) ? config.not_warm.rooms : []).filter(r => id(r?.reason)),
   rooms_path: typeof config.not_warm?.path === 'string' ? config.not_warm.path : ''};
  this._key = null; this.reset();
  if (this._hass) { this.track(); this.refresh(); this.render(); }
 }
 set hass(hass) {
  this._hass = hass;
  if (!this._config) return;
  this.track(); this.refresh();
  // Only a new state of its own entities, language, theme or clock choice redraws; Home Assistant sets hass on every change.
  const key = [...this.entities().map(id => hass?.states?.[id]), locale(hass), darkOf(hass), hass?.locale?.time_format,
   hass?.config?.time_zone];
  if (this._key && key.length === this._key.length && key.every((v, i) => v === this._key[i])) return;
  this._key = key; this.render();
 }
 connectedCallback() {
  // Once a minute: the day strip reaches now, and data that is due is asked again (Home Assistant only).
  if (!this._timer) this._timer = setInterval(() => { if (this._hass && this._config) { this.refresh(); this.render(); } }, TICK_MS);
  this._changed = true;  // back on the page: what happened meanwhile is read again (at most every 5 minutes)
  if (this._hass && this._config) this.refresh();
  // A new width (a phone turned, another column) places the hour marks around "now" again; nothing is asked.
  if (!this._resize && typeof ResizeObserver === 'function') this._resize = new ResizeObserver(() => this.fitTicks());
  this._resize?.observe(this);
  // HA 1.0.1: Home Assistant's own font often arrives after the first drawing and makes the words wider without a new
  // card width ("12 AM" under "now" in the demo at 390 px): the marks are placed again once it is there.
  if (!this._fonts) this._fonts = () => { if (this.isConnected) this.fitTicks(); };
  try { document.fonts?.addEventListener?.('loadingdone', this._fonts); document.fonts?.ready?.then(this._fonts); } catch (e) { /* older browser */ }
 }
 disconnectedCallback() {
  clearInterval(this._timer); this._timer = null;
  this._gen++;  // what is still on its way is dropped when it comes
  this._pending = {history: 0, stats: 0};
  this._resize?.disconnect();
  try { document.fonts?.removeEventListener?.('loadingdone', this._fonts); } catch (e) { /* older browser */ }
 }
 getCardSize() { return 5; }
 getGridOptions() { return {columns: 12, min_columns: 12}; }
 entities() {
  const c = this._config;
  return [c.request, c.activity, c.heating, c.flow, c.hot_water, c.taps, ...c.gas, c.starts, c.mode, c.problem,
   c.modulation, c.code, c.fault, c.dhw, c.starts_hour, ...c.cold.map(r => r.reason)].filter(Boolean);
 }
 degrees(value) { return this.number(Math.round(value)); }
 time(ms) { return clockTime(this._hass, ms); }
 // 10: a temperature line in the entity's own unit (Home Assistant converts a °C sensor for an imperial house).
 inUnit(text, id) {
  const unit = this.st(id)?.attributes?.unit_of_measurement;
  return typeof unit === 'string' && unit && unit !== '°C' && typeof text === 'string' ? text.replace('°C', unit) : text;
 }
 // Whether the E32 drives the boiler. INFO-3: decided from what is SENT (the request's sent_flow_c: null while the Hub does not
 // drive the boiler: watching only, a takeover not confirmed, the first minutes after a start, another thermostat); a Hub that does
 // not report it: not in the trial run, nor before the takeover is confirmed (as the Now card).
 driving() {
  const a = this.st(this._config.request)?.attributes || {};
  return 'sent_flow_c' in a ? numeric(a.sent_flow_c) !== null : a.mode !== 'shadow' && a.control !== 'awaiting_confirmation';
 }
 // INFO-3: what is asked of the boiler, the same answer as the Hub's own pages and the Now card. {asks, would} in the request's
 // unit: asks is what the boiler is sent (0: the Hub drives it and asks nothing), null while it sends nothing; would is then the
 // integration's one would-value (would_c of the flow source sensor, config `source`: e32_flow.would_now), never the request itself.
 // A Hub that does not report what is sent, or a dashboard without the flow source: the request, as before. null without a request.
 asking() {
  const c = this._config, request = this.st(c.request), value = known(request) ? numeric(request.state) : null;
  if (value === null) return null;
  const a = request.attributes || {}, f = a.unit_of_measurement === '°F', inUnit = v => f ? v * 9 / 5 + 32 : v;
  if (!('sent_flow_c' in a)) return this.driving() ? {asks: Math.max(0, value), would: null} : {asks: null, would: value > 0 ? value : null};
  const sent = numeric(a.sent_flow_c);
  if (sent !== null) return {asks: sent > 0 ? inUnit(sent) : 0, would: null};
  const s = this.st(c.source), own = !!s && s.state !== 'unavailable' && 'would_c' in (s.attributes || {});
  const would = own ? numeric(s.attributes.would_c) : value > 0 ? value : null;
  return {asks: null, would: would === null ? null : own ? inUnit(would) : would};
 }

 // -- data: Home Assistant's history and statistics, throttled; never the E32 --------------------------------------
 // The boiler activity as it changes, kept between two history reads (and before the first).
 track() {
  const st = this.st(this._config.activity);
  if (!st) return;
  const t = Date.parse(st.last_changed), last = this._live[this._live.length - 1];
  if (Number.isFinite(t) && (!last || t > last.t || (t === last.t && st.state !== last.s))) this._live.push({s: st.state, t});
  if (this._live.length > 400) this._live.splice(0, this._live.length - 400);
  // A new state, or the same one again since a later moment (a change came and went unseen): read the history again.
  if (this._seen !== undefined && (this._seen !== st.state || this._seenAt !== st.last_changed)) this._changed = true;
  this._seen = st.state; this._seenAt = st.last_changed;
 }
 statIds() { return [...this._config.gas, this._config.starts].filter(id => id && this.st(id)); }
 refresh() {
  const hass = this._hass;
  if (!hass || !this.isConnected || typeof hass.callWS !== 'function') return;
  const now = Date.now(), zone = houseZone(hass), day = midnight(now, zone);
  const busy = key => now - this._pending[key] < PENDING_MS;  // a read that never answers stops nothing for long
  if (this.st(this._config.activity) && !busy('history')
      && (this._fetched.day !== day || (this._changed && now - this._fetched.history >= HISTORY_MS))) this.readHistory(day);
  const ids = this.statIds();
  if (ids.length && !busy('stats') && (this._fetched.statsDay !== day || now - this._fetched.stats >= STATS_MS)) this.readStats(ids, day, zone);
 }
 async readHistory(day) {
  const gen = this._gen, id = this._config.activity;
  this._pending.history = Date.now(); this._changed = false;
  try {
   const result = await this._hass.callWS({type: 'history/history_during_period', start_time: new Date(day).toISOString(),
    entity_ids: [id], minimal_response: true, no_attributes: true});
   if (gen !== this._gen) return;
   const list = changes(result?.[id]);
   this._history = {day, list};
   const newest = list.length ? list[list.length - 1].t : day;
   this._live = this._live.filter(c => c.t > newest);
  } catch (e) {
   if (gen !== this._gen) return;
   this._changed = true;  // tried again with the next change, 5 minutes on
  }
  this._fetched.day = day; this._fetched.history = Date.now(); this._pending.history = 0;
  this.render();
 }
 async readStats(ids, day, zone) {
  const gen = this._gen, hass = this._hass;
  this._pending.stats = Date.now();
  // The 7 whole days before today (the average day under the gas) and today; the line shows the last 7 of them.
  const days = Array.from({length: 8}, (_, i) => midnight(day, zone, i - 7));
  try {
   // Each read on its own: a failing 7-day read keeps today's answers, and the other way round.
   const [week, ...today] = await Promise.all([
    hass.callWS({type: 'recorder/statistics_during_period', start_time: new Date(days[0]).toISOString(), period: 'day',
     statistic_ids: ids, types: ['change']}).catch(() => null),
    ...ids.map(id => hass.callWS({type: 'recorder/statistic_during_period', statistic_id: id, calendar: {period: 'day'},
     types: ['change']}).catch(() => null))]);
   if (gen !== this._gen) return;
   if (week === null && today.every(answer => answer === null)) throw new Error('no statistics');
   const per = {};
   for (const id of ids) {
    const values = Array(8).fill(null);
    for (const row of Array.isArray(week?.[id]) ? week[id] : []) {
     const start = typeof row?.start === 'number' ? row.start : Date.parse(row?.start), change = numeric(row?.change);
     const i = days.findIndex(d => Math.abs(d - start) < DAY_MS / 2);
     if (i >= 0 && change !== null) values[i] = change;
    }
    // Today to the last 5 minutes, as the statistic cards on the Boiler tab. Home Assistant can answer the day's change
    // with the running total of a total-increasing sensor (no sum found before midnight, e.g. just after a restart while
    // the recorder catches up: the demo once showed 28.6 m³ and 173 starts "today"). More than the 7 days before and
    // today together is no day's change: today's own row of the 7-day read stands instead (the hourly statistics).
    const now = numeric(today[ids.indexOf(id)]?.change);
    const before = values.slice(0, 7).filter(v => v !== null), all = values.filter(v => v !== null).reduce((a, b) => a + b, 0);
    if (now !== null && !(before.length && now > all + 1e-6)) values[7] = now;
    per[id] = values;
   }
   this._stats = {day, per};
  } catch (e) {
   if (gen !== this._gen) return;
   if (this._stats?.day !== day) this._stats = null;
  }
  this._fetched.statsDay = day; this._fetched.stats = Date.now(); this._pending.stats = 0;
  this.render();
 }
 // Today's change of the entities (a sum), or null while no statistics exist.
 today(ids) {
  const per = this._stats?.day === midnight(Date.now(), houseZone(this._hass)) ? this._stats.per : null;
  const values = ids.map(id => per?.[id]?.[7]).filter(v => v !== null && v !== undefined);
  return values.length ? values.reduce((a, b) => a + b, 0) : null;
 }

 // -- what the card says ---------------------------------------------------------------------------------------------
 // 1.4.14 S4: an EMS boiler without contact (the request sensor's attribute): nothing it said counts as measured now.
 silent() { return this.st(this._config.request)?.attributes?.boiler_silent === true; }
 // Heating now: the boiler activity, else the boiler's own heating bit, else the E32's request (null: not known).
 heatingOn() {
  if (this.silent()) return null;
  const c = this._config, activity = this.st(c.activity), heating = this.st(c.heating), request = this.st(c.request);
  if (known(activity)) return activity.state === 'heating';
  if (known(heating)) return heating.state === 'on';
  const ask = this.asking(); // INFO-3: from what is sent
  return ask && ask.asks !== null ? ask.asks > 0 : null;
 }
 flow() { const st = this.st(this._config.flow); return known(st) && !this.silent() ? numeric(st.state) : null; }
 // 1.4.14: the mark behind the water temperature while it is your own sensor's (own_water.attributes).
 marked(text) { return this.st(this._config.flow)?.attributes?.source === 'own_sensor' ? text + '\u00a0*' : text; }
 // 1.4.14: whether the Hub only watches along (the request sensor's attribute, only there while it is so): no sentence of ours says it heats or asks.
 watching() { return this.st(this._config.request)?.attributes?.watching === true; }
 // The summer mode's note under the house mode: while the Hub only watches along it says nothing of a room that asks for heat.
 summerMeans(a) { return this.own(a?.watching === true || a?.asks_nothing === true ? 'summer_means_watching' : 'summer_means'); }
 // The band's tone, icon and line. A Hub that only watches along says that in one sentence, unless a problem wins: that your own
 // thermostat controls the boiler only when the Hub heard it in the last hour (else the attribute watching_line says which sentence).
 status() {
  const result = this.boilerStatus();
  // EISEN-KLEIN-8 chapter 14 (V3): a boiler in fault that does not heat, in the words of the Boiler tab's card.
  if (!result.problem && this.faultNotHeating()) return {tone: 'error', icon: ICON.error, line: this.own('fault_no_heat')};
  // 1.4.14 (S6 point 14): a Hub that lets the boiler go and sends nothing says such a sentence too (would_line).
  const attrs = this.st(this._config.request)?.attributes, said = attrs?.watching_line || attrs?.would_line;
  if (!(this.watching() || said) || result.problem) return result;
  return {tone: result.tone, icon: result.icon, line: this.t(['watching_none', 'watching_not_yet', 'watching_no_request'].includes(said) ? said : 'watching')};
 }
 // As the Boiler tab's card: a fault (the display code's, or an OpenTherm boiler's fault flag) while the Hub asks for heat
 // (asks_boiler) and the boiler's "heating" is off.
 faultNotHeating() {
  const c = this._config, code = this.st(c.code), a = known(code) ? code.attributes || {} : {};
  const fault = c.fault && this.st(c.fault)?.state === 'on' || ['blocking', 'locking', 'fault'].includes(a.severity) && !!String(a.meaning || '').trim();
  return !!fault && this.st(c.request)?.attributes?.asks_boiler === true && this.st(c.heating)?.state === 'off';
 }
 // What the boiler does: a problem wins; then what the boiler does; without it the boiler's bits or the request.
 boilerStatus() {
  const c = this._config, problem = this.st(c.problem), activity = this.st(c.activity), flow = this.flow();
  const heating = () => flow !== null ? this.marked(this.inUnit(this.t('status_heating', {flow: this.degrees(flow)}), c.flow)) : this.t('status_heating_plain');
  if (problem?.state === 'on') {
   const reasons = Array.isArray(problem.attributes?.reasons) ? problem.attributes.reasons.filter(r => typeof r === 'string' && r) : [];
   const reason = typeof problem.attributes?.reason === 'string' && problem.attributes.reason ? problem.attributes.reason
    : reasons[0] || this.stateText(problem);
   return {tone: 'error', icon: ICON.error, line: this.t('attention', {reason}), problem: true, reasons};
  }
  if (!this.silent() && known(activity) && KIND[activity.state]) {
   const kind = KIND[activity.state];
   if (kind === 'heat') return {tone: 'heat', icon: ICON.heat, line: heating()};
   if (kind === 'rest') return {tone: 'rest', icon: ICON.rest, line: this.t('idle')};
   // The glossary's words for hot water: a tap open, keeping hot water warm; heating the tank in the activity's own.
   const words = {tapping: 'tap_open', hot_water: 'hot_water', keep_warm: 'keeping_warm'}[activity.state];
   return {tone: kind, icon: ICON[kind], line: words ? this.t(words) : this.stateText(activity) || ACTIVITY_EN[activity.state]};
  }
  const bit = this.silent() ? null : this.st(c.heating), water = this.silent() ? null : this.st(c.hot_water);
  if (bit?.state === 'on') return {tone: 'heat', icon: ICON.heat, line: heating()};
  if (water?.state === 'on') return {tone: 'water', icon: ICON.water, line: this.t('hot_water')};
  if (bit?.state === 'off' && (!water || water.state === 'off')) return {tone: 'rest', icon: ICON.rest, line: this.t('idle')};
  // Nothing from the boiler itself: the E32's request. In the trial run the old thermostat runs the boiler, so the band
  // stays grey and says what the E32 would ask.
  // INFO-3: decided from what is sent (asking): what the boiler is sent as the request, else what the Hub would ask.
  const ask = this.asking(), asked = (key, v) => this.inUnit(this.t(key, {flow: this.degrees(v)}), c.request);
  // R13 round 3 (P9): every room that is on lost its reading and the Hub still holds the boiler: say what it means, not a figure.
  if (ask && ask.asks !== null && this.st(c.request)?.attributes?.control === 'stopped_measurement_lost')
   return ask.asks > 0 ? {tone: 'heat', icon: ICON.heat, line: asked('lost_heat', ask.asks), fromRequest: true}
    : {tone: 'rest', icon: ICON.rest, line: this.t('lost_none'), fromRequest: true};
  if (ask && ask.asks > 0) return {tone: 'heat', icon: ICON.heat, line: asked('request', ask.asks), fromRequest: true};
  if (ask && ask.asks === null && ask.would !== null) return {tone: 'rest', icon: ICON.rest, line: asked('would_ask', ask.would), fromRequest: true};
  if (ask) return {tone: 'rest', icon: ICON.rest, line: this.t(ask.asks === 0 ? 'no_request' : 'no_wish'), fromRequest: true};
  return {tone: 'wait', icon: ICON.wait, line: this.t('waiting')};
 }
 // A value of an entity in the config, or null (missing, unknown, not a number).
 value(id) { const st = this.st(id); return known(st) ? numeric(st.state) : null; }
 // The boiler in a few words: its burner power ("burner 37 %") and, only with a fault or a maintenance notice, its
 // display code ("code on the boiler 3L 214", 1.4.14, as the Hub page); the code's meaning in the tooltip. Each part
 // only while it has a value; null without either.
 halted() { return this.st(this._config.request)?.attributes?.halted === true; }
 faultMeans() {
  if (!this.faultNotHeating()) return '';
  const code = this.st(this._config.code), a = known(code) ? code.attributes || {} : {};
  const meaning = typeof a.meaning === 'string' ? a.meaning.trim() : '', text = known(code) ? code.state.replace(/[\s.]/g, '') : '';
  return meaning && text ? this.own('fault_means', {display: text, meaning}) : '';
 }
 boilerWords() {
  if (this.silent()) return null;
  const c = this._config, parts = [], power = this.value(c.modulation), code = this.st(c.code);
  let title = '';
  // As the boiler reports it: up to 140 % while some boilers heat hot water (1.4.2, review R142 F1).
  if (power !== null && !this.halted()) parts.push(['power', this.t('burner', {n: this.number(Math.max(0, Math.min(250, Math.round(power))))})]);
  const text = known(code) ? code.state.replace(/[\s.]/g, '') : '';
  const a = text ? code.attributes || {} : {}, severity = typeof a.severity === 'string' ? a.severity : null;
  if (text && text !== '--' && !['normal', 'waiting'].includes(severity)) {
   // A fault's cause number with it, as the Boiler tab's Now card ("3L 214").
   const cause = Number.isInteger(a.cause) && severity ? ' ' + a.cause : '';
   parts.push(['code', this.t('code', {display_code: text + cause})]);
   title = typeof a.meaning === 'string' ? a.meaning.trim() : '';
  }
  if (!parts.length) return null;
  const box = make('p', {class: 'boiler', 'data-boiler': '', title: title || null});
  parts.forEach(([key, words], i) => box.append(...(i ? [' · '] : []), make('span', {['data-' + key]: ''}, words)));
  return box;
 }
 // S6 point 16: why the Hub heats on a low setting below 8 °C, while it waits for the confirmation or lost every reading (the band
 // then names what the boiler does; from the request alone it says the lost one itself).
 lowNote(status) {
  const a = this.st(this._config.request)?.attributes;
  // S6 point 23: a boiler that does not answer is said in the Hub's words; every reading lost and nothing sent: why it rests.
  if (a?.boiler_silent === true) return this.own('no_answer');
  if (a?.control === 'stopped_measurement_lost' && a.sent_flow_c === 0 && !status.fromRequest) return this.t('lost_none');
  if (!(a?.sent_flow_c > 0)) return null;
  if (a.control === 'awaiting_confirmation') return this.own('low_waits');
  return a.control === 'stopped_measurement_lost' && !status.fromRequest ? this.t('lost_heat') : null;
 }
 // The line under it: the rooms that want heat and the boiler request.
 wanting(status) {
  const request = this.st(this._config.request);
  // 1.4.14: a Hub that only watches along has no rooms that want heat to list; nor one that may not say a room asks (no_ask).
  if (!known(request) || this.watching() || request.attributes?.would_line) return '';
  const rooms = (!request.attributes?.no_ask && Array.isArray(request.attributes?.rooms) ? request.attributes.rooms : [])
   .filter(room => room && room.demand === true);
  const ask = this.asking(), out = [];
  if (rooms.length) out.push(rooms.length === 1 ? this.t('wants_one') : this.t('wants', {n: this.number(rooms.length)}));
  // INFO-3: what is sent as the request, else what the Hub would ask (asking), never the request itself while nothing is sent
  const shown = !ask || status.fromRequest ? null : ask.asks > 0 ? ['request', ask.asks] : ask.asks === null && ask.would !== null ? ['would_ask', ask.would] : null;
  if (shown) out.push(this.inUnit(this.t(shown[0], {flow: this.degrees(shown[1])}), this._config.request));
  return out.join(' · ');
 }

 render() {
  const hass = this._hass, config = this._config;
  if (!hass || !config) return;
  const root = this.shadowRoot, focused = root.activeElement?.dataset?.focus;
  theme(this, hass);
  const card = make('ha-card', darkOf(hass) ? {class: 'dark'} : {}), wrap = make('div', {class: 'wrap', role: 'group', 'aria-label': this.t('title')});
  card.append(wrap);
  const status = this.status();
  wrap.append(this.statusStrip(status));
  const low = this.lowNote(status);
  if (low) wrap.append(make('p', {class: 'note', 'data-low': ''}, low));
  if (status.reasons?.length) {
   // Every reason, behind "All reasons" (kept open over a redraw).
   const details = make('details', {class: 'reasons'}), list = make('ul'), summary = make('summary', {'data-focus': 'reasons'}, this.t('all_reasons'));
   status.reasons.forEach((reason, i) => list.append(this.reasonItem(reason, i)));
   details.append(summary, list);
   details.open = this._open;
   // The click comes before the toggle (which is a later task): a redraw in between keeps it.
   summary.addEventListener('click', () => { this._open = !details.open; });
   details.addEventListener('toggle', () => { if (details.isConnected) this._open = details.open; });
   wrap.append(details);
  }
  // After a problem and its reasons: the Hub's Overview sorts "the boiler kept burning" above "not warm enough".
  const cold = this.coldLine();
  if (cold) wrap.append(cold);
  const house = this.houseFigure();
  if (house) wrap.append(house);
  const hint = this.seasonHint();
  if (hint) wrap.append(hint);
  const figures = this.figures(status);
  if (figures) wrap.append(figures);
  const strip = this.dayStrip();
  if (strip) wrap.append(strip);
  root.replaceChildren(make('style', {}, STYLE), card);
  if (focused) root.querySelector(`[data-focus="${focused}"]`)?.focus({preventScroll: true});
  this.fitTicks();
 }
 // P2: a stop's reason says first what happened, then numbered steps, one instruction each; a question stays with the
 // sentence after it. "the Hub page" is a link while Home Assistant knows the Hub's address (the sensor's hub_page).
 reasonItem(reason, i) {
  const item = this.reasonText(reason, i), folds = this.st(this._config.problem)?.attributes?.reason_folds;
  // L102: what the Hub keeps behind one tap at a stop (the way back to your old thermostat, the explanation); kept open over a redraw.
  for (const [title, lines] of Array.isArray(folds) && Array.isArray(folds[i]) ? folds[i] : []) {
   const fold = make('details', {'data-fold': title}), summary = make('summary', {'data-focus': 'fold-' + i + '-' + title}, title), key = i + ':' + title;
   fold.append(summary, ...lines.map(line => make('p', {}, line)));
   fold.open = (this._folds ||= new Set()).has(key);
   // As "All reasons": remembered at the tap, since a redraw can come before the toggle (which is a later task).
   summary.addEventListener('click', () => { this._folds[fold.open ? 'delete' : 'add'](key); });
   fold.addEventListener('toggle', () => { if (fold.isConnected) this._folds[fold.open ? 'add' : 'delete'](key); });
   item.append(fold);
  }
  return item;
 }
 reasonText(reason, i) {
  const heads = this.st(this._config.problem)?.attributes?.reason_heads, head = Array.isArray(heads) ? heads[i] : 0;
  if (!(head > 0) || !this.halted()) return make('li', {}, reason);
  const parts = reason.split('\n\n'), item = make('li'), steps = make('ol');
  const filled = (tag, text) => { const e = make(tag); e.append(...this.linked(text)); return e; };
  for (const part of parts.slice(0, head)) item.append(filled('p', part));
  for (const part of parts.slice(head)) {
   let held = '';
   for (const sentence of part.split(/(?<=[.?!])\s+/)) {
    if (sentence.endsWith('?')) { held += sentence + ' '; continue; }
    steps.append(filled('li', held + sentence)); held = '';
   }
   if (held) steps.append(filled('li', held.trim()));
  }
  if (steps.children.length) item.append(steps);
  return item;
 }
 linked(text) {
  const url = this.st(this._config.request)?.attributes?.hub_page, found = typeof url === 'string' && /de pagina van de Hub|the Hub page/i.exec(text);
  if (!found) return [text];
  return [text.slice(0, found.index), make('a', {href: url, target: '_blank', rel: 'noreferrer', 'data-hub-page': ''}, found[0]), text.slice(found.index + found[0].length)];
 }
 // H4: one line, a tap opens the Rooms tab (its card says why and what to do); gone as soon as no room carries it.
 coldLine() {
  const c = this._config, rooms = c.cold.filter(r => this.st(r.reason)?.attributes?.not_warm_enough);
  if (!rooms.length) return null;
  const words = COLD[lang(this._hass)];
  const text = rooms.length === 1 ? words.one.replace('{room}', rooms[0].name || '') : words.more.replace('{n}', this.number(rooms.length));
  const line = make('button', {type: 'button', class: 'cold', 'data-not-warm': '', 'data-focus': 'cold'});
  line.append(icon('mdi:alert-circle-outline'), make('span', {}, text), icon('mdi:chevron-right'));
  line.addEventListener('click', () => {
   try { history.pushState(null, '', c.rooms_path); } catch (e) { return; }
   window.dispatchEvent(new CustomEvent('location-changed', {detail: {replace: false}}));
  });
  return line;
 }
 statusStrip(status) {
  const config = this._config;
  const box = make('div', {class: 'status tone-' + status.tone, 'data-status': status.tone});
  const main = make('div', {class: 'main'}), words = make('div', {class: 'words'});
  words.append(make('p', {class: 'line'}, status.line));
  // P1: at a stop the box says what it means, not who wants heat. P4: at a fault, what the boiler's code means.
  const halted = status.problem && this.halted(), means = halted ? this.own('halted') : this.faultMeans();
  const sub = means ? '' : this.wanting(status);
  if (means) words.append(make('p', {class: 'sub', 'data-means': ''}, means));
  if (sub) words.append(make('p', {class: 'sub'}, sub));
  main.append(icon(status.icon), words);
  box.append(main);
  const boiler = this.boilerWords();
  if (boiler) box.append(boiler);
  if (status.problem) {
   // A tap leads to the fix: Repairs (Home Assistant's own navigation: the new path and location-changed). The link
   // is the icon and the words, with a chevron that says so (1.4.1: the house mode is a figure of its own).
   Object.assign(main.dataset, {focus: 'problem'});
   main.setAttribute('role', 'link'); main.setAttribute('tabindex', '0');
   main.append(icon('mdi:chevron-right', {class: 'go'}));
   const go = () => {
    try { history.pushState(null, '', '/config/repairs'); } catch (e) { /* not on a Home Assistant page */ }
    window.dispatchEvent(new CustomEvent('location-changed', {detail: {replace: false}}));
   };
   main.addEventListener('click', go);
   main.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  }
  return box;
 }
 figures(status) {
  const config = this._config, list = [];
  // The band says what the boiler does, heating or not; only a problem takes its place, and then this figure says it.
  if (status.problem && [config.activity, config.heating, config.request].some(id => this.st(id))) {
   const on = this.heatingOn(), flow = this.flow();
   const power = this.halted() && !this.silent() ? this.value(config.modulation) : null;
   list.push(this.figure('heating', this.t('heating'), this.halted() ? (power > 0 ? this.own('halted_burns', {n: this.number(Math.round(power))}) : this.own('halted_idle'))
    : on === null ? null
    : on ? (flow !== null ? this.marked(this.t('heating_on', {flow: this.degrees(flow)})) : this.t('heating_on_plain')) : this.t('heating_off')));
  }
  const taps = this.st(config.taps);
  if (taps) {
   const n = known(taps) ? numeric(taps.state) : null, activity = this.st(config.activity), water = this.st(config.hot_water);
   const running = !this.silent() && (known(activity) ? RUNNING.has(activity.state) : water?.state === 'on');
   const count = n === null ? null : Math.round(n), num = count === null ? null : this.number(count);
   const box = this.figure('hot_water', this.t('hot_water'), count === null ? null
    : count === 0 ? this.t('taps_none') : count === 1 ? this.t('taps_one') : this.t('taps', {n: num}), num,
    running ? make('p', {class: 'note running', 'data-running': ''}, this.t('running')) : null);
   // As the sketch ("vandaag · boiler 65 °C"): the hot water's temperature under the taps.
   const hot = this.silent() ? null : this.value(config.dhw);
   if (hot !== null) box.append(make('p', {class: 'note', 'data-dhw': ''}, this.inUnit(this.t('water', {t: this.degrees(hot)}), config.dhw)));
   list.push(box);
  }
  const gas = config.gas.filter(id => this.st(id));
  if (gas.length) list.push(this.gasFigure(gas));
  if (this.st(config.starts)) {
   const starts = this.today([config.starts]), num = starts === null ? null : this.number(Math.round(starts));
   // As the sketch ("vandaag · 1 in het laatste uur"): the starts in the last hour under today's.
   const hour = this.value(config.starts_hour);
   list.push(this.figure('starts', this.t('starts_today'), num, num, hour === null ? null
    : make('p', {class: 'note', 'data-last-hour': ''}, this.t('last_hour', {n: this.number(Math.round(hour))}))));
  }
  if (!list.length) return null;
  // As the sketch: two by two on a phone (an odd last one across both), one row on a wide card (≥ 720 px), as many
  // columns as figures.
  const grid = make('div', {class: 'figures'});
  grid.style.setProperty('--n', list.length);
  if (list.length % 2) list[list.length - 1].classList.add('p2');
  for (const f of list.slice(0, 2)) f.classList.add('top');
  grid.append(...list);
  return grid;
 }
 // 1.4.1: a row under the band: the house mode large, beside it (under it on a phone) its meaning in one line and the
 // next planned holiday; a tap opens the house mode (as the band's chip did). Null without the house mode select.
 houseFigure() {
  const config = this._config, st = this.st(config.mode);
  if (!st) return null;
  const hass = this._hass, a = st.attributes || {}, mode = known(st) ? st.state : null;
  const box = make('div', {class: 'house', 'data-figure': 'house', 'data-mode': mode, role: 'button', tabindex: '0', 'data-focus': 'mode'});
  const head = make('div', {class: 'house-mode'}), notes = make('div', {class: 'house-notes'});
  box.append(head, notes);
  head.append(make('p', {class: 'label'}, this.own('house_mode')));
  if (mode === null) head.append(valueOf(null));
  else {
   const text = this.stateText(st), name = text && text !== mode ? text : OWN[lang(hass)].modes[mode] || OWN.en.modes[mode] || mode;
   const value = make('p', {class: 'value mode', 'data-value': ''});
   value.append(icon(MODE_ICON[mode] || 'mdi:home-account'), make('span', {'data-name': ''}, name));
   head.append(value);
  }
  const deg = value => finite(value) ? value.toLocaleString(locale(hass), {maximumFractionDigits: 1}) : null;
  const presence = {home: 'house_home', away: 'house_away'}[a.presence];
  const until = clockMoment(hass, a.until);
  const means = {auto: () => (presence && this.word('room_reason.state_attributes.presence.state.' + presence)) || this.own('auto_who'),
   home: () => this.own('home_means'),
   away: () => deg(a.away_temperature) !== null ? this.own('away_means', {t: deg(a.away_temperature)}) : this.own('away_plain'),
   holiday: () => until ? this.own('holiday_until', {date: until.replace(/\s/g, NBSP)}) : '',
   summer: () => this.summerMeans(a)}[mode];
  const line = means ? means() : '';
  if (line) notes.append(make('p', {class: 'note', 'data-means': ''}, line));
  // The next planned holiday (E32 rc.4, the select's holidays), by its dates in the house's zone and the viewer's language.
  const next = (Array.isArray(a.holidays) ? a.holidays : []).find(h => h && Date.parse(h.from) > Date.now() && Number.isFinite(Date.parse(h.until)));
  if (next && mode !== 'holiday') {
   const day = iso => { try { return new Date(iso).toLocaleDateString(locale(hass), {day: 'numeric', month: 'short', timeZone: houseZone(hass)}); }
    catch (e) { return String(iso).slice(0, 10); } };
   notes.append(make('p', {class: 'note', 'data-holiday': ''},
    this.own('next_holiday', {from: day(next.from).replace(/\s/g, NBSP), until: day(next.until).replace(/\s/g, NBSP)})));
  }
  box.addEventListener('click', () => this.moreInfo(config.mode));
  box.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); this.moreInfo(config.mode); } });
  return box;
 }
 // 1.4.1 (HA-SUMMER): the season hint of the house mode select (its season_hint {kind, since_day} while Home Assistant
 // shows it): the question in one line and ONE text button that answers it, summer mode on, or off to the mode before
 // it (previous_mode when the select offers it, else Automatic). Switching the mode dismisses the hint in the
 // integration; there is no "not now" here (the hint goes after a week, or from the phone's notification). Null without.
 seasonHint() {
  const config = this._config, st = this.st(config.mode), h = st?.attributes?.season_hint;
  const kind = h && typeof h === 'object' ? h.kind : null;
  if (!known(st) || (kind !== 'summer_on' && kind !== 'summer_off')) return null;
  const a = st.attributes, options = Array.isArray(a.options) ? a.options : null, before = a.previous_mode;
  const option = kind === 'summer_on' ? 'summer'
   : typeof before === 'string' && before !== 'summer' && (!options || options.includes(before)) ? before : 'auto';
  const key = kind + '/' + h.since_day;
  if (this._hint?.key !== key) this._hint = {key, busy: false, error: ''};
  const box = make('div', {class: 'hint', role: 'status', 'data-hint': kind});
  box.append(icon('mdi:white-balance-sunny'), make('p', {class: 'hint-words'}, this.own(kind)));
  const button = make('button', {type: 'button', class: 'hint-act', 'data-focus': 'hint', 'data-option': option},
   this.own(kind === 'summer_on' ? 'switch_on' : 'switch_off'));
  if (this._hint.busy) button.disabled = true;
  button.addEventListener('click', async () => {
   const hint = this._hint;
   if (hint.busy || typeof this._hass?.callService !== 'function') return;
   hint.busy = true; hint.error = ''; this.render();
   try { await this._hass.callService('select', 'select_option', {entity_id: config.mode, option}); }
   catch (e) { hint.error = failedSentence(e) ? this.own('mode_failed', {reason: failedSentence(e)}) : this.own('mode_failed_plain'); }
   hint.busy = false; this.render();
  });
  box.append(button);
  if (this._hint.error) box.append(make('p', {class: 'hint-error', role: 'alert', 'data-error': ''}, this._hint.error));
  return box;
 }
 gasFigure(ids) {
  // 1.4.14: an OpenTherm boiler whose lowest flame is not certain (energy_use.py burner_least_rough): the label says "rough
  // estimate" and every figure here is a whole number of kWh, never a m³ with a decimal.
  const first = this.st(ids[0])?.attributes, rough = ids.some(id => this.st(id)?.attributes?.burner_least_rough === true);
  const factor = rough && first?.unit_of_measurement !== 'kWh' ? numeric(first?.kwh_per_m3) ?? 9.77 : 1, digits = rough ? 0 : 1;
  const unit = rough ? 'kWh' : first?.unit_of_measurement;
  // Without statistics (a recorder that keeps none of these sensors, or a failing read) the sensors' own figures:
  // their attributes today and last_7_days (energy_use.py; today included in the 7 days).
  const attribute = key => { const values = ids.map(id => numeric(this.st(id)?.attributes?.[key]));
   return values.every(v => v !== null) ? values.reduce((a, b) => a + b, 0) : null; };
  const stats = this.today(ids), total = stats !== null ? stats : attribute('today');
  const num = total === null ? null : this.number(total * factor, digits);
  // Without a gas meter the sensors estimate the gas from the burner (estimate: true): the label says so (glossary).
  const estimate = ids.some(id => this.st(id)?.attributes?.estimate === true);
  const amount = num === null ? null : num + (typeof unit === 'string' && unit ? NBSP + unit : '');
  const box = this.figure('gas', rough ? this.own('gas_rough') : this.t(estimate ? 'gas_estimate' : 'gas_today'),
   rough && amount !== null ? this.own('gas_about', {value: amount}) : amount, num);
  // The last 7 days: the gas of every day that has statistics; no line before there are two days. Under it the
  // average whole day of the week before today, once there are two.
  const per = this._stats?.day === midnight(Date.now(), houseZone(this._hass)) ? this._stats.per : null;
  const day = i => { const values = ids.map(id => per?.[id]?.[i]).filter(v => v !== null && v !== undefined);
   return values.length ? values.reduce((a, b) => a + b, 0) : null; };
  const points = [], whole = [];
  for (let i = 0; i < 7; i++) { const v = day(i + 1); if (v !== null) points.push({i, v}); }
  for (let i = 0; i < 7; i++) { const v = day(i); if (v !== null) whole.push(v); }
  const unitText = typeof unit === 'string' && unit ? NBSP + unit : '';
  if (points.length >= 2) {
   const row = make('div', {class: 'trend'});
   // "; " between the values: a comma is the decimal separator in Dutch.
   const label = this.t('week', {values: points.map(p => this.number(p.v * factor, digits)).join('; ') + unitText});
   row.append(box.querySelector('.value'), sparkline(points, label));
   box.append(row);
  }
  let average = null, days = 0;
  if (whole.length >= 2) { average = whole.reduce((a, b) => a + b, 0) / whole.length; days = whole.length; }
  else if (!per || ids.every(id => (per[id] || []).every(v => v === null))) {
   // No statistics at all: the 6 whole days before today from the sensors' last 7 days, once they hold some gas.
   const week = attribute('last_7_days'), now = attribute('today');
   if (week !== null && now !== null && week - now > 0) { average = (week - now) / 6; days = 6; }
  }
  if (average !== null)
   box.append(make('p', {class: 'note', 'data-average': ''}, this.t('per_day', {n: this.number(days), value: this.number(average * factor, digits) + unitText})));
  // With a gas meter: what the meter rose today beyond the boiler's gas (a gas fire, a hob), one line under the figure,
  // so the two numbers together are the meter's rise (WP15). Never without a meter, never while it is nothing.
  const other = estimate ? null : numeric(ids.map(id => this.st(id)?.attributes?.other_today).find(v => numeric(v) !== null));
  if (other !== null && other > 0)
   box.append(make('p', {class: 'note', 'data-other': ''}, this.t('other_today', {value: this.number(other, 1) + unitText})));
  return box;
 }
 // The day so far, as the sketch: a 10 px rounded track from midnight to midnight, what the boiler did on it up to now
 // (the rest of the day paler), the hours and "now" under it.
 dayStrip() {
  const config = this._config, activity = this.st(config.activity);
  if (!known(activity)) return null;
  const zone = houseZone(this._hass), now = Date.now(), start = midnight(now, zone), end = midnight(now, zone, 1);
  const history = this._history?.day === start ? this._history.list : [];
  const newest = history.length ? history[history.length - 1].t : -Infinity;
  const list = [...history, ...this._live.filter(c => c.t > newest)];
  const current = {s: activity.state, t: Date.parse(activity.last_changed)};
  if (Number.isFinite(current.t) && (!list.length || current.t > list[list.length - 1].t)) list.push(current);
  const pct = ms => (ms - start) / (end - start) * 100;
  const box = make('div', {class: 'today'}), legend = make('ul', {class: 'legend'});
  const drawn = runs(list, start, now).filter(r => r.kind);
  const shown = legendFor(activity.attributes?.hot_water_tank === true, new Set(drawn.map(r => r.kind)));
  for (const [kind, key] of shown) {
   const li = make('li', {'data-key': kind});
   li.append(make('i', {class: kind}), this.t(key));
   legend.append(li);
  }
  const title = make('span', {class: 'today-title'}, this.t('today_since'));
  const strip = make('div', {class: 'strip', 'data-strip': ''}), spoken = {heat: [], water: [], keep: [], charge: []};
  drawn.forEach((r, i) => {
   const prev = drawn[i - 1], colored = r.kind !== 'rest', span = this.time(r.start) + '–' + this.time(r.end);
   const word = colored ? this.t(LEGEND.find(l => l[0] === r.kind)[1]) : this.t('idle');
   const seg = make('div', {class: ['seg', r.kind, i === 0 ? 'first' : '', i === drawn.length - 1 ? 'last' : '',
    colored && prev && prev.kind !== 'rest' && prev.end >= r.start ? 'gap' : ''].filter(Boolean).join(' '),
   style: `left:${pct(r.start).toFixed(3)}%;width:${(pct(r.end) - pct(r.start)).toFixed(3)}%`, title: word + ' ' + span, 'data-kind': r.kind});
   strip.append(seg);
   if (colored) spoken[r.kind].push(span);
  });
  const said = LEGEND.filter(([kind]) => spoken[kind].length).map(([kind, key]) => this.t(key) + ' ' + spoken[kind].join(', '));
  strip.setAttribute('role', 'img');
  strip.setAttribute('aria-label', this.t('today') + ': ' + (said.length ? said.join('; ') : this.t('idle')) + '.');
  const ticks = make('div', {class: 'ticks', 'aria-hidden': 'true'}), p = parts(now, zone), twelve = hour12(this._hass);
  for (const hour of [0, 6, 12, 18]) {
   const at = wallTime(p.year, p.month - 1, p.day, hour, zone);
   let text = String(hour).padStart(2, '0');
   if (twelve) try { text = new Date(at).toLocaleTimeString(locale(this._hass), {hour: 'numeric', hour12: true, timeZone: zone}); } catch (e) { /* 24 h */ }
   ticks.append(make('span', {style: `left:${pct(at).toFixed(3)}%`, 'data-hour': hour}, text));
  }
  // "now" where the strip ends; at the very start or end of the day it keeps inside the card.
  const here = pct(now);
  ticks.append(make('span', {class: 'now' + (here > 94 ? ' end' : here < 3 ? ' start' : ''), style: `left:${here.toFixed(3)}%`}, this.t('now')));
  box.append(title, legend, strip, ticks);
  return box;
 }
 // An hour mark that "now" would cover steps aside (its place is plain from the others); measured, so in any language.
 // 1.4.2: two hour marks that would come closer than 6 px (a narrow phone, a 12-hour clock, a font that arrives late)
 // keep their distance too: the later one steps aside, so every other mark goes when the card is too narrow.
 fitTicks() {
  const ticks = this.shadowRoot?.querySelector('.ticks'), now = ticks?.querySelector('.now');
  if (!now) return;
  const hours = [...ticks.querySelectorAll('[data-hour]')];
  for (const span of hours) span.style.visibility = '';
  const a = now.getBoundingClientRect();
  if (!a.width) {  // not laid out yet (drawn before it was on the page): a few frames later, or a new width places them
   this._fitTries = (this._fitTries || 0) + 1;
   if (this.isConnected && !this._fitLater && this._fitTries <= 10)
    this._fitLater = requestAnimationFrame(() => { this._fitLater = 0; this.fitTicks(); });
   return;
  }
  this._fitTries = 0;
  let last = null;
  for (const span of hours) {
   const b = span.getBoundingClientRect();
   if ((b.right + 6 > a.left && b.left - 6 < a.right) || (last && b.left - 6 < last.right)) span.style.visibility = 'hidden';
   else last = b;
  }
 }
}

// Yesterday in figures (the Learning view): the scoreboard's headline figures, each from its own sensor, large as on
// the house card; a tap shows that sensor's history (more-info). States only: nothing is asked.
class OpenThermostatYesterday extends OpenThermostatCard {
 constructor() { super(); this.attachShadow({mode: 'open'}); this._key = null; }
 setConfig(config) {
  const id = entityId, room = config?.room && id(config.room.entity)
   ? {entity: config.room.entity, name: typeof config.room.name === 'string' ? config.room.name : ''} : null;
  const c = {room, starts: id(config?.starts), gas: id(config?.gas), degree_days: id(config?.degree_days)};
  if (!room && !c.starts && !c.gas && !c.degree_days)
   throw new Error('This card needs a "Yesterday" sensor of Emthera (room: {entity: sensor.…, name: …}, starts, gas or degree_days: sensor.…); the Emthera dashboard adds it for you.');
  this._config = c; this._key = null;
  if (this._hass) this.render();
 }
 set hass(hass) {
  this._hass = hass;
  if (!this._config) return;
  const c = this._config, key = [c.room?.entity, c.starts, c.gas, c.degree_days].map(id => id && hass?.states?.[id])
   .concat([locale(hass), darkOf(hass)]);
  if (this._key && key.every((v, i) => v === this._key[i])) return;
  this._key = key; this.render();
 }
 getCardSize() { return 3; }
 getGridOptions() { return {columns: 12, min_columns: 6}; }
 render() {
  const hass = this._hass, c = this._config;
  if (!hass || !c) return;
  const root = this.shadowRoot, focused = root.activeElement?.dataset?.focus, list = [];
  const value = (st, attribute) => known(st) ? numeric(attribute ? st.attributes?.[attribute] : st.state) : null;
  // As the sketch: the label small and muted, the value (its unit and words too) 22 px bold; "—" while not known.
  const add = (key, entity, label, text, muted) => {
   const box = make('div', {class: 'figure', 'data-figure': key, 'data-focus': key, role: 'button', tabindex: '0'});
   // A figure not measured: "—", with the words for it as its title and for a screen reader (1.4.1).
   box.append(make('p', {class: 'label'}, label), make('p', {class: 'value' + (text === null || muted ? ' unknown' : ''),
    ...(text === null ? {title: this.own('not_measured'), 'aria-label': this.own('not_measured'), 'data-missing': ''} : {})}, text === null ? DASH : text));
   box.addEventListener('click', () => this.moreInfo(entity));
   box.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); this.moreInfo(entity); } });
   list.push(box);
  };
  const room = c.room && this.st(c.room.entity);
  if (room) {
   // Minutes after the program's switch time that the room was warm (scoreboard.py): late, early or on time.
   // An hour or more as hours and minutes ("1 h 12 min late"); no warm-up yesterday (the sensor unknown: the room off,
   // away or on holiday) in words, muted, instead of "—" under a label that says it was warm.
   const minutes = value(room), m = minutes === null ? null : Math.round(minutes), num = m === null ? null : this.number(Math.abs(m));
   const long = m !== null && Math.abs(m) >= 60 ? {h: this.number(Math.floor(Math.abs(m) / 60)), m: this.number(Math.abs(m) % 60)} : null;
   // A whole hour as the dashboard says it: "1 h late", never "1 h 0 min late" (HA 1.0.1, R4-17).
   const hours = late => long && Math.abs(m) % 60 === 0 ? this.t(late ? 'late_h' : 'early_h', long) : long && this.t(late ? 'late_hours' : 'early_hours', long);
   const none = m === null && room.state === 'unknown';
   // The firmware records a room that did not get warm within 3 hours after the switch as 180 min late (ArrivalLearner):
   // that is no lateness to count, so it says so, muted as "no warm-up yesterday".
   const never = minutes !== null && minutes >= NOT_WARM_MIN;
   // A room that was not warm (no warm-up, or not within 3 hours) is labelled with the question, not "was warm".
   const name = c.room.name || room.attributes?.friendly_name || c.room.entity;
   const how = m === null || m === 0 ? null : long ? hours(m > 0) : this.t(m > 0 ? 'late' : 'early', {m: num});
   add('room', c.room.entity, this.t(none || never ? 'warm_on_time' : 'warm', {room: name}),
    none ? this.t('no_warmup') : never ? this.t('not_warm') : m === null ? null : m === 0 ? this.t('on_time')
     : window.emtheraOnTime(m) ? this.t(m > 0 ? 'within_late' : 'within_early', {m: num}) : how, none || never);
  }
  const plain = (key, entity, label, v, unit, rough = false) => {
   const num = v === null ? null : this.number(v, rough ? 0 : 1), text = num === null ? null : num + (unit ? NBSP + unit : '');
   add(key, entity, label, rough && text !== null ? this.own('gas_about', {value: text}) : text);
  };
  const starts = this.st(c.starts), gas = this.st(c.gas), degrees = this.st(c.degree_days);
  if (starts) plain('starts', c.starts, this.t('yesterday_starts'), value(starts));
  if (gas) {
   const unit = gas.attributes?.unit_of_measurement, rough = gas.attributes?.burner_least_rough === true;  // 1.4.14: as today's gas
   // One unit for gas: where today's is in m³ (the dashboard says so), the boiler's kWh of yesterday is said in m³ too.
   const perM3 = !rough && unit === 'kWh' ? numeric(c.gas_kwh_per_m3) : null, v = value(gas);
   plain('gas', c.gas, rough ? this.own('gas_rough_yesterday') : this.t('yesterday_heating'), perM3 && v !== null ? v / perM3 : v,
    perM3 ? 'm³' : typeof unit === 'string' ? unit : '', rough);
  }
  if (degrees) plain('degree_days', c.degree_days, this.t('degree_days'), numeric(degrees.attributes?.degree_days));
  theme(this, hass);
  const card = make('ha-card', darkOf(hass) ? {class: 'dark'} : {}), wrap = make('div', {class: 'wrap'});
  if (list.length) {
   // Two by two (a pair of pairs), as the sketch; an odd last one across both columns.
   const grid = make('div', {class: 'figures'});
   if (list.length % 2) list[list.length - 1].classList.add('p2');
   grid.append(...list);
   wrap.append(grid);
  }
  card.append(wrap);
  root.replaceChildren(make('style', {}, YESTERDAY_STYLE), card);
  if (focused) root.querySelector(`[data-focus="${focused}"]`)?.focus({preventScroll: true});
 }
}
// Other dashboard cards (HACS resources) may later replace window.customElements with a scoped-registry
// polyfill whose get() does not see elements defined before it; Home Assistant then reports "Custom element
// doesn't exist". So: define now, and again (a fresh subclass) whenever the registry in use lacks the element.
// Never throws. (The same guard as e32-week-card.js, room-status-card.js and heating-curve-card.js.)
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
 // A HACS card may replace window.customElements later (the owner's HA, 31 Oct 2026: an intermittent
 // "Configuration error" on the week view): a cheap check every 0.5 s puts the element back in the registry in
 // use, and Home Assistant's error card then rebuilds the card. 1.4.2 (P22): only for the first 30 s, when the other
 // cards load; after that a navigation (location-changed) or the page coming back into view checks again, so no
 // timer runs for ever on a wall tablet.
 const timer = setInterval(check, 500);
 setTimeout(() => clearInterval(timer), 30000);
 document.addEventListener('visibilitychange', check);
 return check;
};
ensureDefined('openthermostat-house', OpenThermostatHouse);
ensureDefined('openthermostat-yesterday', OpenThermostatYesterday);
window.customCards = window.customCards || [];
for (const [type, name, description] of [
 ['openthermostat-house', 'Emthera house', 'The house at a glance: what the boiler does now, today in figures and the day so far.'],
 ['openthermostat-yesterday', 'Emthera yesterday in figures', 'Yesterday\u2019s headline figures: a room warm on time, burner starts per heating hour, gas for heating and degree-days.']])
 if (!window.customCards.some(c => c.type === type)) window.customCards.push({type, name, description});
