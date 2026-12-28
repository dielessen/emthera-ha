/* The Learning view's two cards (OpenThermostat, E32 rc.5): one module, one versioned URL.

   openthermostat-heating-curve — water temperature by outdoor temperature. Reads the attributes of the "Water
   temperature by weather compensation" sensor (e32_flow.py), all in °C (its state is converted on an imperial
   system, so the card never draws from it): the slope in use and where it comes from (standard, learned, or
   estimated from the house), the standard slope from the water temperature in hard frost, the room temperature
   the curve starts from, the outdoor temperature now, the water temperature limits, the line's own value now
   (base_c) and what weather compensation asks (flow_c). It draws what the E32 Home page draws
   (data/html/house.html):
     water = room + slope × max(0, room − outdoor), within the lowest and highest water temperature,
   the standard line dashed, the learned one solid with the gain between them as a soft band, "Now" on the line
   (with what the E32 asks when the room correction adds to it) and the hard-frost point (−10 °C). A crosshair
   reads any outdoor temperature (pointer, touch or arrow keys); the values are also a table. Plain inline SVG;
   marks 2 px, markers with a ring in the card colour. `show_name: false` leaves the card's own title out where a
   heading above it says it (the Learning view).

   openthermostat-knowledge — what the E32 knows: a ring with the percentage beside the headline "The E32 knows
   your house: 70 %" and, below them, the learning path (1.4.3, the Knowledge sensor's ``path``, insight.py): one
   label per part, green with a check once learned, amber with a clock while it is still learning with what it still
   needs ("Warm-up Slaapkamer · 4 of 6"); a part Home Assistant cannot tell about gets no label.

   openthermostat-boiler-learned (1.4.3) — what the E32 learned from the boiler, as tiles: the highest water it goes
   to by itself in today's outdoor band and the most the E32 asks there, its rest, the water from which it burns
   steadily and the water from which it starts heating; only tiles with a value; while nothing is learned the
   Boiler response sensor's sentence. Its own EN/NL words (the viewer's language).

   1.4.3 (design 4.3, one story about the water temperature): "Now" on the curve says what the E32 asks and how much
   the rooms add ("E32 asks 42 °C" over "+5 °C for the rooms"), and the line's learned steepness is a sentence under it.

   The words are the integration's translations (strings.json entity.sensor.flow_curve.state_attributes.chart
   and entity.sensor.knowledge.state_attributes.card), so every viewer reads them in their own Home Assistant
   language; English is only the last resort. Colours: the validated chart steps of the E32 pages
   (history-chart.js), selected per mode, never an inverted light theme. */
const PREFIX = 'component.emthera.entity.sensor.';
const CURVE_TEXT = {title: 'Water temperature by outside temperature', standard: 'Standard', learned: 'Learned for your house',
 house: 'Estimated from your house', now: 'Now', frost: 'At −10 °C with {room} °C inside: {flow} °C',
 now_point: '{outdoor} °C outside → {flow} °C', at: 'At {outdoor} °C outside',
 lower: '{n} °C cooler than standard', higher: '{n} °C warmer than standard', outdoor: 'Outside temperature (°C)',
 water: 'Water to heating (°C)', caption: 'The colder it is outside, the warmer the water. The Hub learns the line for your house and keeps it as low as it can.',
 values: 'Show the values', outside: 'Outside', off: 'Weather compensation is off; the lines show what it would ask.',
 waiting: 'The Hub has not reported its weather compensation yet.',
 // What the rooms add on top of the line, in one sentence under the chart (the Hub page's own).
 // flow.source_reason: the Hub asks the line although it has learned another water.
 reason_no_reading: 'The Hub now follows the heating curve. A cold room did not always give a temperature in the last three hours. Check that the thermometer in that room works.',
 reason_reading_new: 'The Hub now follows the heating curve: a cold room has under three hours of readings. If this still shows after three hours, check that the thermometer works.',
 rooms_why: 'The Hub now asks {flow} °C. That is {n} °C above the line, because a room is still cold.',
 rooms_why_would: 'The Hub would now ask {flow} °C. That is {n} °C above the line, because a room is still cold.',
 slope_learned: 'Learned for your house: the water gets about {s} °C warmer for every degree colder outside.',
 slope_house: 'Estimated from your house: the water gets about {s} °C warmer for every degree colder outside.',
 slope_standard: 'The standard line for now: the water gets about {s} °C warmer for every degree colder outside.',
 // CURVE-1: what the Hub asks (the lowest water temperature in effect over the line of the house), the line of the house, why.
 hub_asks: 'The heating curve',
 why_boiler: 'Your boiler only burns steadily from {floor} °C.', why_start: 'Your boiler only starts heating from {floor} °C.', why_set: 'The lowest water temperature is set to {floor} °C.', why_plan: "The Hub's lowest water temperature is {floor} °C.",
 why_part: 'The Hub does not ask for less, so above {x} °C outside the water stays at {floor} °C.',
 why_whole: 'The Hub does not ask for less, so it asks {floor} °C at every outside temperature now.',
 // INFO-2 (T2): the Hub asks the boiler nothing now: what it would ask; in watching only the legend and the sentence too. (T4) Why
 // "Now" is off the thick line: the learned ceiling (the rooms' correction has its own sentence, rooms_why).
 now_would: '{outdoor} °C outside → would ask {flow} °C',
 why_part_would: 'The Hub would not ask for less. So above {x} °C outside the water would stay at {floor} °C.',
 why_whole_would: 'The Hub would not ask for less, so it would ask {floor} °C at every outside temperature now.',
 why_top: 'Your lowest water temperature ({floor} °C) is above your highest ({top} °C). So the Hub asks {top} °C.', why_top_would: 'Your lowest water temperature ({floor} °C) is above your highest ({top} °C). So the Hub would ask {top} °C.',
 // klein 5 (H1): a floor circuit's bound, in the Hub page's own sentences (above the lowest, under it) and its line under the table.
 why_floor: 'The floor allows at most {top} °C. The Hub asks that, even though the lowest water temperature is {floor} °C.', why_floor_would: 'The floor allows at most {top} °C. The Hub would ask that, even though the lowest water temperature is {floor} °C.',
 why_low: 'The floor allows at most {c} °C. The lowest water temperature comes first: the Hub asks {floor} °C.', why_low_would: 'The floor allows at most {c} °C. The lowest water temperature comes first: the Hub would ask {floor} °C.',
 // S6 point 20: the Hub cannot know (the request's warm_up_says "none"): what there is, as the Hub's curve page.
 why_top_none: 'Your lowest water temperature ({floor} °C) is above your highest ({top} °C).',
 why_floor_none: 'The floor allows at most {top} °C. The lowest water temperature is {floor} °C.',
 why_low_none: 'The floor allows at most {c} °C. The lowest water temperature is {floor} °C.',
 floor_cap: 'At most {c} °C for the floor',
 why_max_only: 'The highest water temperature is {max} °C.',
 ceiling_held: 'Normally asks at most (learned from your boiler)',
 // SMALL-FIXES-1 (point 93): the boiler's lowest water is a limit of the boiler (dotted line, one legend entry); one sentence says what the
 // water is now while the line of the house decides.
 limit_steady: 'Your boiler burns steadily from {floor} °C', limit_start: 'Your boiler starts heating from {floor} °C', limit_set: 'Lowest water temperature set: {floor} °C',
 now_line: 'The water is now {flow} °C: the line of your house at {outdoor} °C outside.',
 now_line_would: 'The Hub would now ask {flow} °C: the line of your house at {outdoor} °C outside.',
 started_again: 'The heating curve was learned while your boiler was heating at its lowest temperature. The Hub starts again from the standard curve.'};
// INFO-2 (T2), INFO-3 (M3, S5): these texts take their would-form whenever the Hub asks the boiler nothing (decided from what is sent:
// asks_c null), never while something is sent; a Hub that does not send the lowest: in the trial run and before the takeover is confirmed.
const WOULD = {rooms_why: 'rooms_why_would', why_part: 'why_part_would', why_whole: 'why_whole_would', why_top: 'why_top_would'};
// The integration's words for what decides the water temperature (sensor flow_source), for the label of "Now".
const SOURCE_TEXT = {rule: 'Room control', learned: 'Learned water temperature', optimum_start: 'Smart warm-up (early start)', plan: 'The heating plan'};
const KNOWLEDGE_TEXT = {title: 'How well the Hub knows your home', ring: 'How well the Hub knows your home: {pct} %', hint: 'It learns by itself while the heating runs.',
 done: 'It has learned everything it needs. It keeps checking as the seasons change.',
 waiting: 'It is too early to say. The Hub learns by itself.', path: 'What it learns', learned: '{name}: learned', busy: '{name}: still learning'};
// openthermostat-boiler-learned's own words (1.4.3), English and Dutch, in the viewer's language.
const BOILER_TEXT = {
 en: {ceiling: 'If the Hub asks for this water {when}, your boiler stops by itself. Normally the Hub asks at most {asks}', ceiling_off: 'If the Hub asks for this water {when}, your boiler stops by itself. With Smart warm-up on, the Hub would normally ask at most {asks}',
  ceiling_none: 'With this water {when}, your boiler stops by itself.',
  ceiling_would: 'What if the Hub asked for this water {when}? Then your boiler would stop by itself.\nNormally the Hub would ask at most {asks}', ceiling_off_would: 'What if the Hub asked for this water {when}? Then your boiler would stop by itself.\nWith Smart warm-up on, the Hub would normally ask at most {asks}',
  band_low: 'below {high} °C outside', band: 'at {low} to {high} °C outside', band_high: 'from {low} °C outside', band_none: 'at today’s outside temperature',
  rest: 'rest each time the boiler reaches its temperature', steady: 'burns steadily from this water', start: 'starts heating from this water',
  min: '{n} min', explanation: 'Explanation'},
 nl: {ceiling: 'Vraagt de Hub zulk water {when}, dan stopt je ketel vanzelf. Normaal vraagt de Hub hoogstens {asks}', ceiling_off: 'Vraagt de Hub zulk water {when}, dan stopt je ketel vanzelf. Met Slim opwarmen aan zou de Hub normaal hoogstens {asks} vragen',
  ceiling_none: 'Met zulk water {when} stopt je ketel vanzelf.',
  ceiling_would: 'Zou de Hub zulk water {when} vragen? Dan zou je ketel vanzelf stoppen.\nNormaal zou de Hub hoogstens {asks} vragen', ceiling_off_would: 'Zou de Hub zulk water {when} vragen? Dan zou je ketel vanzelf stoppen.\nMet Slim opwarmen aan zou de Hub normaal hoogstens {asks} vragen',
  band_low: 'onder {high} °C buiten', band: 'bij {low} tot {high} °C buiten', band_high: 'vanaf {low} °C buiten', band_none: 'bij de buitentemperatuur van nu',
  rest: 'rust telkens als de ketel zijn temperatuur bereikt', steady: 'brandt rustig door vanaf dit water', start: 'begint te verwarmen vanaf dit water',
  min: '{n} min', explanation: 'Uitleg'}};
// BoilerResponse: the boiler holds about its ceiling + 2 °C (insight.HELD_ABOVE_CEILING_C).
const HELD_ABOVE_CEILING_C = 2;
// Material Design Icons (v7.4.47, Apache 2.0), inline: the learning path's labels.
const PATH_ICONS = {
 'check': 'M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z',
 'clock-outline': 'M12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22C6.47,22 2,17.5 2,12A10,10 0 0,1 12,2M12.5,7V12.25L17,14.92L16.25,16.15L11,13V7H12.5Z'
};
// The axes (°C): outdoor −15..20 (wider when it is colder or warmer now), water 20..80. FROST: the design point.
const X0 = -15, X1 = 20, Y0 = 20, Y1 = 80, FROST = -10;
const COLORS = `--hc-learned:#00876f;--hc-now:#b5600c;--hc-learned-soft:rgba(0,135,111,.13);--hc-now-soft:rgba(181,96,12,.18);--hc-asks:rgba(0,135,111,.45)`;
const DARK = `--hc-learned:#239c8a;--hc-now:#c97a2c;--hc-learned-soft:rgba(35,156,138,.2);--hc-now-soft:rgba(201,122,44,.24);--hc-asks:rgba(35,156,138,.5)`;
// 1.4.1: the design tokens of CONTRACT-1.4.1 §8 on the host (the kit, the cards and the planner share names and values).
const BASE = `:host{display:block;
--ot-space:8px;--ot-radius:12px;--ot-radius-s:8px;--ot-touch:44px;--ot-motion:150ms ease;
--ot-text-xl:22px;--ot-line-xl:28px;--ot-text-l:17px;--ot-line-l:24px;--ot-text-m:15px;--ot-line-m:22px;--ot-text-s:14px;--ot-line-s:20px;
--ot-bg:var(--card-background-color);--ot-fg:var(--primary-text-color);--ot-fg-2:var(--secondary-text-color);
--ot-line:var(--divider-color);--ot-accent:var(--primary-color);--ot-on-accent:var(--text-primary-color, #fff);
--ot-heat-ink:#a1500f;--ot-heat-fill:#fbe9db;--ot-along-ink:#886100;--ot-along-fill:#f8efcf;--ot-water-ink:#1f5fa8;--ot-water-fill:#dde9f8;
--ot-rest-ink:#5f6368;--ot-rest-fill:#ebedf0;--ot-attention-ink:#b3261e;--ot-attention-fill:#f9dedc;
/* CONTRACT-1.4.1 §8 (amended): filled buttons and text buttons, readable on HA's default accent */
--ot-fill:color-mix(in srgb,var(--ot-accent) 72%,#000);--ot-link:color-mix(in srgb,var(--ot-accent) 60%,var(--ot-fg));
/* 1.4.3 design §6: "learned" in green, its ink 60 % mixed with the text colour; tiles raised 2.5 % text on the card */
--ot-ok:var(--success-color,#43a047);--ot-ok-ink:color-mix(in srgb,var(--ot-ok) 60%,var(--ot-fg));
--ot-ok-fill:color-mix(in srgb,var(--ot-ok) 16%,var(--ot-bg,#fff));--ot-raised:color-mix(in srgb,var(--ot-fg) 2.5%,var(--ot-bg,#fff));
color:var(--ot-fg)}
:host([data-theme="dark"]){--ot-heat-ink:#f0a060;--ot-heat-fill:rgba(240,160,96,.18);--ot-along-ink:#e6c35c;--ot-along-fill:rgba(230,195,92,.18);
--ot-water-ink:#7fb3f0;--ot-water-fill:rgba(127,179,240,.18);--ot-rest-ink:#b0b4ba;--ot-rest-fill:rgba(176,180,186,.18);
--ot-attention-ink:#f2857c;--ot-attention-fill:rgba(242,133,124,.18)}
:host([data-theme="dark"]){--ot-raised:color-mix(in srgb,var(--ot-fg) 5%,var(--ot-bg,#1c1c1c))}
ha-card{display:block;padding:16px;border-radius:var(--ot-radius);color:var(--ot-fg);${COLORS};
--hc-surface:var(--ha-card-background,var(--card-background-color,#fff));--hc-muted:var(--secondary-text-color,#6b6b6b);--hc-grid:var(--divider-color,rgba(127,127,127,.22))}
ha-card.dark{${DARK}}h2{margin:0 0 4px;font-size:1.05rem;font-weight:600;line-height:1.35;overflow-wrap:anywhere}
p{margin:0;line-height:1.45}.muted{color:var(--hc-muted);font-size:.9rem}@media(max-width:480px){ha-card{padding:12px}}`;
const CURVE_STYLE = `${BASE}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;margin:2px 0 6px;padding:0;list-style:none;font-size:.875rem;color:var(--hc-muted)}
.legend li{display:inline-flex;align-items:center;gap:6px;max-width:100%}
.key{display:inline-block;flex:none;width:18px;border-top:2px solid var(--hc-learned)}.key.asks{border-top:6px solid var(--hc-asks);border-radius:3px}.key.standard{border-top:2px dashed var(--hc-muted)}.key.limit{border-top:2px dotted var(--ot-fg)}
.key.now{width:10px;height:10px;border:0;border-radius:50%;background:var(--hc-now);box-shadow:0 0 0 3px var(--hc-now-soft)}
.plot{position:relative;touch-action:pan-y}svg{display:block;max-width:100%;height:auto;overflow:visible;-webkit-tap-highlight-color:transparent}
svg:focus{outline:none}svg:focus-visible{outline:2px solid var(--primary-color);outline-offset:4px;border-radius:4px}
.grid{stroke:var(--hc-grid);stroke-width:1;shape-rendering:crispEdges}.tick{font-size:12px;fill:var(--hc-muted);font-variant-numeric:tabular-nums}
.axis-title{font-size:12px;fill:var(--hc-muted)}.band{fill:var(--hc-learned-soft);stroke:none}
.line{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.line.learned{stroke:var(--hc-learned)}.line.asks{stroke:var(--hc-asks);stroke-width:6}
.line.standard{stroke:var(--hc-muted);stroke-dasharray:6 5}.line.limit{stroke:var(--ot-fg);stroke-width:2;stroke-dasharray:1 5}.point{stroke:var(--hc-surface);stroke-width:2}
.point.learned,.point.asks{fill:var(--hc-learned)}.point.standard{fill:var(--hc-muted)}.point.now{fill:var(--hc-now)}.halo{fill:var(--hc-now-soft)}
.label{font-size:12.5px;font-weight:600;fill:var(--primary-text-color);paint-order:stroke;stroke:var(--hc-surface);stroke-width:4px;stroke-linejoin:round}
.label .sub{font-weight:400;fill:var(--hc-muted)}.leader{stroke:var(--hc-muted);stroke-width:1}
.cross{stroke:var(--primary-text-color);stroke-opacity:.35;stroke-width:1;shape-rendering:crispEdges}.hit{fill:transparent;cursor:crosshair}
.tip{position:absolute;top:0;left:0;z-index:1;min-width:132px;padding:6px 10px;border-radius:8px;pointer-events:none;font-size:.875rem;line-height:1.35;
background:var(--hc-surface);color:var(--primary-text-color);border:1px solid var(--hc-grid);box-shadow:0 2px 10px rgba(0,0,0,.18)}.tip[hidden]{display:none}
.tip-head{color:var(--hc-muted);margin-bottom:2px;white-space:nowrap}.tip-row{display:flex;align-items:center;gap:8px;white-space:nowrap}
.tip-row b{font-weight:600;font-variant-numeric:tabular-nums}.tip-row span{color:var(--hc-muted)}
.caption{margin:8px 0 0;color:var(--hc-muted);font-size:.9rem}.note{margin:6px 0 0;font-size:.9rem}
.slope{margin:8px 0 0;font-size:var(--ot-text-m);line-height:var(--ot-line-m)}.why{margin:8px 0 0;font-size:var(--ot-text-m);line-height:var(--ot-line-m)}.why[hidden]{display:none}
details{margin:8px 0 0}summary{cursor:pointer;color:var(--primary-color);font-size:.9rem;padding:6px 0;min-height:24px}
table{border-collapse:collapse;color:inherit;font-size:.875rem;font-variant-numeric:tabular-nums;margin-top:4px}th,td{padding:4px 12px 4px 0;text-align:right;vertical-align:bottom;overflow-wrap:normal}td{white-space:nowrap}
th{font-weight:500;color:var(--hc-muted)}th:first-child,td:first-child{text-align:left}tr+tr td{border-top:1px solid var(--hc-grid)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}`;
const KNOWLEDGE_STYLE = `${BASE}
.head{display:flex;align-items:center;gap:14px}.ring{flex:none;width:72px;height:72px}.ring .track{stroke:var(--hc-learned-soft)}
.ring .fill{stroke:var(--hc-learned)}.ring text{font-size:16px;font-weight:600;fill:var(--primary-text-color)}
.done{margin-top:12px}
.path{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0;padding:0;list-style:none}
.chip{display:inline-flex;align-items:center;gap:6px;min-height:26px;max-width:100%;box-sizing:border-box;padding:4px 10px;border-radius:13px;
font-size:var(--ot-text-s);line-height:var(--ot-line-s);font-weight:500}
.chip span{min-width:0;overflow-wrap:anywhere}.chip .ic{display:inline-flex;flex:none;width:15px;height:15px}.chip svg{display:block;width:100%;height:100%}
.chip.learned{background:var(--ot-ok-fill);color:var(--ot-ok-ink)}.chip.busy{background:var(--ot-along-fill);color:var(--ot-along-ink)}`;
const BOILER_STYLE = `${BASE}
ha-card{padding:12px 16px}.sentence{margin:0 0 8px;font-size:var(--ot-text-m);line-height:var(--ot-line-m);color:var(--ot-fg-2)}
.wrap{container:boiler/inline-size}summary{min-height:44px;line-height:44px;cursor:pointer;font-size:var(--ot-text-m)}.tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.tile{display:flex;flex-direction:column;justify-content:space-between;gap:4px;min-width:0;min-height:84px;box-sizing:border-box;padding:10px 12px;
border-radius:var(--ot-radius-s);background:var(--ot-raised)}
.value{margin:0;font-size:26px;line-height:32px;font-weight:300;font-variant-numeric:tabular-nums;white-space:nowrap}
.label{margin:0;white-space:pre-line;font-size:var(--ot-text-s);line-height:var(--ot-line-s);color:var(--ot-fg-2);overflow-wrap:anywhere}
@container boiler (min-width:560px){.tiles{grid-template-columns:repeat(var(--n,3),minmax(0,1fr))}}`;

const finite = value => typeof value === 'number' && Number.isFinite(value);
const numeric = value => { const n = typeof value === 'string' && value.trim() !== '' ? Number(value) : value; return finite(n) ? n : null; };
const locale = hass => hass?.locale?.language || hass?.language || 'en';
// Dark: Home Assistant's theme when it says so, else the browser's colour scheme (CONTRACT-1.4.1 §8).
const darkOf = hass => {
 if (typeof hass?.themes?.darkMode === 'boolean') return hass.themes.darkMode;
 try { return window.matchMedia('(prefers-color-scheme: dark)').matches; } catch (e) { return false; }
};
const theme = (host, hass) => { if (darkOf(hass)) host.setAttribute('data-theme', 'dark'); else host.removeAttribute('data-theme'); };
const SVG = 'http://www.w3.org/2000/svg';
const make = (tag, attrs = {}, text) => {
 const e = tag.startsWith('svg:') ? document.createElementNS(SVG, tag.slice(4)) : document.createElement(tag);
 for (const [k, v] of Object.entries(attrs)) if (v !== null && v !== undefined) e.setAttribute(k, v);
 if (text !== undefined) e.textContent = text;
 return e;
};
// SMALL-FIXES-1 (point 93): the words of the boiler's lowest water as a limit, only where it is news (the boiler's own lowest or one the
// user set, not the plan's built-in one); null otherwise.
const limitOf = data => data.lowest !== null && data.lowest <= (data.high ?? Infinity)
 && (data.lowestSource === 'boiler' || data.lowestSource === 'steady' || (data.lowestSource === 'plan' && data.lowestAutomatic === false))
 ? (data.lowestSource === 'plan' ? 'limit_set' : data.lowestSource === 'boiler' ? 'limit_start' : 'limit_steady') : null;
// WeatherCurve::baseCentiC as the E32 computes it, within the water temperature limits where they are known.
const water = (slope, room, low, high) => outdoor =>
 Math.min(high ?? Infinity, Math.max(low ?? -Infinity, room + slope * Math.max(0, room - outdoor)));

/* The chart, drawn into `host` (a .plot element) at its own width; `t(key, values)` gives a text and `n(value,
   digits)` a number in the viewer's language. `keep` ({at, focus}) carries the crosshair and the keyboard focus
   over a redraw (a new state, a new width), so a tooltip being read stays. Returns what the table reads. */
function drawCurve(host, data, t, n, keep = {at: null, focus: false}) {
 const width = Math.max(260, Math.round(host.clientWidth || 320)), M = {left: 34, right: 12, top: 24, bottom: 42};
 const plotH = Math.round(Math.min(240, Math.max(168, width * 0.5))), height = M.top + plotH + M.bottom;
 const x0 = data.outdoor !== null && data.outdoor < X0 ? Math.floor((data.outdoor - 1) / 5) * 5 : X0;
 const x1 = data.outdoor !== null && data.outdoor > X1 ? Math.ceil((data.outdoor + 1) / 5) * 5 : X1;
 const px = v => M.left + (v - x0) / (x1 - x0) * (width - M.left - M.right);
 const py = v => M.top + (Y1 - Math.min(Y1, Math.max(Y0, v))) / (Y1 - Y0) * plotH;
 const svg = make('svg:svg', {width, height, viewBox: `0 0 ${width} ${height}`, tabindex: '0', role: 'img'});
 const tip = make('div', {class: 'tip', hidden: ''}), live = make('span', {class: 'sr', 'aria-live': 'polite'});
 const was = keep.at, refocus = keep.focus; // before the old chart goes (a browser may blur it on the way out)
 host.replaceChildren(svg, tip, live); // in the document first, so the labels can be measured
 const layer = cls => svg.appendChild(make('svg:g', {class: cls}));
 const grid = layer('axes'), marks = layer('marks'), labels = layer('labels'), cross = layer('crosshair');
 for (let v = Y0; v <= Y1; v += 10) {
  grid.append(make('svg:line', {class: 'grid', x1: M.left, x2: width - M.right, y1: py(v), y2: py(v)}),
   make('svg:text', {class: 'tick', x: M.left - 8, y: py(v) + 4, 'text-anchor': 'end'}, n(v)));
 }
 for (let v = Math.ceil(x0 / 5) * 5; v <= x1; v += 5)
  grid.append(make('svg:text', {class: 'tick', x: px(v), y: M.top + plotH + 18, 'text-anchor': 'middle'}, n(v)));
 grid.append(make('svg:text', {class: 'axis-title', x: (M.left + width - M.right) / 2, y: height - 4, 'text-anchor': 'middle'}, t('outdoor')),
  make('svg:text', {class: 'axis-title', x: M.left - 30, y: 12}, t('water')));
 // CURVE-1: a Hub that sends the lowest water temperature in effect (lowest_flow_c): the line of the house is drawn without it,
 // and what the Hub asks is the highest of the two, never above the highest water temperature. A Hub that does not send it
 // is drawn as before (the lines within the plan's limits).
 const modern = data.lowest !== null;
 const standard0 = data.standardSlope !== null ? water(data.standardSlope, data.room, modern ? null : data.low, data.high) : null;
 const own0 = data.learned ? water(data.slope, data.room, modern ? null : data.low, data.high) : null;
 const house = own0 || standard0;
 // 1.4.10 (the owner's rule): the heating curve a user sees IS what the Hub asks: there is one line, the thick one of the house;
 // the raw line below the lowest, the standard line and the dotted lowest are not drawn. Without the lowest water temperature
 // (an older Hub) the line is the house line within the plan's limits (already applied by water() above).
 const standard = null, own = null;
 // klein 5 (H1): a floor circuit's bound, as the Hub's page reads it (heat-curve.html): never under the lowest water temperature
 // (the plan's, the boiler's own); a soft bound never under the steady-burn floor either. floorCap: the floor's own figure, only
 // where it is what the Hub asks; raised: the lowest water temperature goes first.
 const circuit = modern ? data.circuit : null;
 const least = Math.max(data.low ?? -Infinity, data.boilerMin ?? -Infinity, data.lowestSource === 'plan' || data.lowestSource === 'boiler' ? data.lowest : -Infinity);
 const soft = data.lowestSource === 'steady' && !data.steadyAbove && data.asks !== null;
 const bound = circuit === null ? Infinity : Math.max(soft ? data.lowest : circuit, least);
 const top = Math.min(data.high ?? Infinity, bound);
 const floorCap = circuit !== null && bound === circuit ? circuit : null;
 const raised = circuit !== null && bound > circuit && bound < (data.high ?? Infinity);
 const askLine = modern ? v => Math.min(top, Math.max(house(v), data.lowest)) : house;
 // INFO-2 (T5): a figure of a line is what the Hub asks there: the engine rounds the line UP (FlowPolicy: (base + 99) / 100, base to
 // 0.01 °C), before the lowest and the highest; the drawn lines stay exact.
 const up = v => Math.ceil(v - 0.005), lineAt = f => v => modern ? up(f(v)) : Math.min(data.high ?? Infinity, Math.max(data.low ?? -Infinity, up(f(v))));
 const askAt = modern ? v => Math.min(top, Math.max(up(house(v)), data.lowest)) : lineAt(house);
 const sample = f => { const out = []; for (let v = x0; v <= x1 + 1e-9; v += 0.25) out.push([px(v), py(f(v))]); return out; };
 const path = points => 'M' + points.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('L');
 const lines = [];
 if (standard && own) marks.append(make('svg:path', {class: 'band', d: path([...sample(own), ...sample(standard).reverse()]) + 'Z'}));
 if (askLine) { const s = sample(askLine); lines.push(s); marks.append(make('svg:path', {class: 'line asks', 'data-line': 'asks', d: path(s)})); }
 const limitKey = limitOf(data);
 if (standard) { const s = sample(standard); lines.push(s); marks.append(make('svg:path', {class: 'line standard', 'data-line': 'standard', d: path(s)})); }
 if (own) { const s = sample(own); lines.push(s); marks.append(make('svg:path', {class: 'line learned', 'data-line': 'learned', d: path(s)})); }
 // The hard-frost point of what the Hub asks (the line in use without a lowest), and the gain over the standard, told only
 // where the line of the house is what the Hub asks.
 const used = askLine || house, usedAt = askAt || lineAt(house), frost = usedAt(FROST);
 const gain = own && standard && (!modern || usedAt(FROST) === up(own(FROST))) ? Math.round(standard(FROST) - own(FROST)) : 0;
 // INFO-2 (T1, T2): "Now" is what the Hub asks the boiler now (asks_c: what it is sent), else what it would ask: with heat its request
 // with the lowest (would_c), without heat the thick line here (the line's own value base_c, rounded up, within the lowest and the
 // highest). The point stands on the line itself; its figure is rounded up as the Hub asks.
 // INFO-3 (S2): from the line itself (as the table and the crosshair), never from base_c, which is published to 0.1 °C while the
 // engine rounds its base in 0.01 °C up.
 const idleAt = round => data.outdoor === null || !modern ? null
  : Math.min(data.high ?? Infinity, Math.max(round(house(data.outdoor)), data.lowest));
 // Unable to know and nothing sent: no "would", no deed of the Hub.
 const asking = modern && data.asks !== null, unknown = data.none && !asking;
 const would = modern && !asking && !unknown && data.would !== null ? data.would : null;
 // CURVE-1 (C4): one sentence why, when the lowest water temperature decides somewhere in the drawn range and is news: the
 // boiler's own lowest or the user's setting, not the plan's built-in one.
 let why = '';
 const quiet = !unknown && (modern ? !asking : data.trial === true), wouldKey = key => quiet && WOULD[key] ? WOULD[key] : key;
 const suffix = asking ? '' : unknown ? '_none' : '_would';
 // 1.4.10: where the line is flat, one note says why, whatever the source of the lowest (plan, boiler, steady).
 // klein 5 (H1): a floor circuit's bound goes first: the lowest above it, or the lowest at or above it with the floor's own figure
 // the most the Hub asks: the Hub page's own sentences.
 const floorTop = floorCap !== null && floorCap < (data.high ?? Infinity) && data.low !== null;
 const unit = text => text.replace(/ °C/g, '\u00a0°C');
 // 1.4.14 (point 14): a line that is flat over the whole drawn range always has a note, also with the lowest at or above the highest
 // water temperature (the Hub then asks the highest: FlowPolicy keeps every request within it) and from a Hub without the lowest.
 // The sentences are the Hub page's own (heat-curve.html why_top).
 const flat = askLine(x0) - askLine(x1) < 1e-9, floorC = modern ? data.lowest : data.low, floorSource = modern ? data.lowestSource : 'plan';
 const capped = floorC !== null && data.high !== null && floorC >= data.high;
 // "asks the highest" is not said while what it asks, or a Hub without the lowest says it asks, is something less: then the two figures.
 const less_than_high = data.high !== null && (modern ? asking && data.asks < data.high - 0.5 : data.now !== null && data.now < data.high - 0.5);
 const highest = () => t('why_max_only', {max: n(Math.round(data.high))});
 if (raised)
  why = unit(t('why_low' + suffix, {c: n(Math.round(circuit)), floor: n(Math.round(bound))}));
 else if (floorTop && data.lowest >= floorCap)
  why = unit(t('why_floor' + suffix, {floor: n(Math.round(data.lowest)), top: n(Math.round(floorCap))}));
 else if (floorC !== null && ['plan', 'boiler', 'steady'].includes(floorSource)) {
  let below = 0, count = 0, cross = null;
  for (let v = x0; v <= x1 + 1e-9; v += 0.25) {
   count++;
   if (house(v) < floorC - 1e-9) { below++; if (cross === null && v > x0) cross = v - 0.25 + 0.25 * (house(v - 0.25) - floorC) / (house(v - 0.25) - house(v)); }
  }
  const floor = n(Math.round(floorC)), atFloor = flat && Math.abs(askLine(x0) - floorC) < 1e-9;
  const source = t(floorSource === 'plan' ? (data.lowestAutomatic === false ? 'why_set' : 'why_plan') : floorSource === 'boiler' ? 'why_start' : 'why_boiler', {floor});
  // INFO-2 (T4): "does not ask for less" is not said while what the Hub sends lies under the lowest (a hard floor limit).
  const less = unknown || (modern ? data.steadyAbove || asking && data.asks < data.lowest - 0.5 : data.now !== null && data.now > floorC + 0.5);
  // "Higher than your highest" only when it is: with the two equal, or a request under the highest, the two figures.
  if (capped) why = less_than_high || Math.round(floorC) <= Math.round(data.high) ? source + ' ' + highest()
   : unit(t(unknown ? 'why_top_none' : wouldKey('why_top'), {floor, top: n(Math.round(data.high))})); // a figure and its unit stay together
  else if (atFloor || (modern && below))
   why = source + (less ? '' : ' ' + (below === count || atFloor ? t(wouldKey('why_whole'), {floor}) : t(wouldKey('why_part'), {floor, x: n(Math.ceil(cross - 1e-9) || 0)})));
 }
 if (!why && flat && data.high !== null && Math.abs(askLine(x0) - data.high) < 1e-9) why = highest(); // a room at or above it
const solid = data.house ? 'house' : 'learned'; // the solid line's words: learned, or estimated from the house
 marks.append(make('svg:circle', {class: 'point ' + (own0 ? 'learned' : 'standard'), 'data-point': 'frost', cx: px(FROST), cy: py(used(FROST)), r: 4.5}));
 // "Now" sits on the line: the E32's own value of it (base_c), else the line here at the outdoor temperature now;
 // what weather compensation asks with the room correction (flow_c) is told beside it when it differs.
 // CURVE-1 (C3): with the lowest, "Now" stands on what the Hub asks now: its own request while it heats (asks_c), else what it
 // would ask now; a source other than the line (smart warm-up, room control, the plan) is named under it.
 const idle = idleAt(up);
 const base = data.outdoor === null ? null : modern ? (asking ? data.asks : would ?? idle)
  : data.base !== null ? Math.min(data.high ?? Infinity, Math.max(data.low ?? -Infinity, data.base)) : used(data.outdoor);
 const nowAt = data.outdoor === null ? null : modern && !asking && would === null ? idleAt(v => v) : base;
 // EISEN-KLEIN-8 chapter 14 (V1): every reading lost and nothing sent: no water the Hub asks or would ask, so no "Now".
 const showNow = base !== null && !data.lost;
 const nowRows = showNow ? [t(quiet ? 'now_would' : 'now_point', {outdoor: n(data.outdoor, 1), flow: n(Math.round(!modern && data.now !== null ? data.now : base))})] : [];
 // 1.4.14: the number after the arrow is what the Hub asks (from a Hub without the lowest: with the rooms' correction). What the
 // rooms add above the line is said in a whole sentence under the chart.
 let rooms = '';
 const roomsSay = (asked, above) => { if (above >= 1) rooms = t(wouldKey('rooms_why'), {flow: n(asked), n: n(above)}); };
 if (showNow && !modern && !unknown && data.now !== null) roomsSay(Math.round(data.now), Math.round(data.now) - Math.round(base));
 if (showNow && modern && (asking || would !== null) && SOURCE_TEXT[data.source]) nowRows.push(t('source:' + data.source));
 else if (showNow && modern && (asking || would !== null) && idle !== null) {
  // INFO-2 (T4): a request of the line 1 °C or more off the thick line here: the rooms' correction above it, the learned ceiling under it.
  const off = Math.round(base) - idle;
  if (off >= 1) roomsSay(Math.round(base), off);
  else if (off <= -1 && data.held !== null && Math.round(base) <= data.held) nowRows.push(t('ceiling_held'));
  else if (off <= -1 && floorCap !== null && Math.round(base) <= floorCap) nowRows.push(t('floor_cap', {c: n(floorCap)}));
 }
 if (showNow) {
  marks.append(make('svg:circle', {class: 'halo', cx: px(data.outdoor), cy: py(nowAt), r: 12}),
   make('svg:circle', {class: 'point now', 'data-point': 'now', cx: px(data.outdoor), cy: py(nowAt), r: 5}));
 }
 // Labels, most important first; each takes the first of its places that overlaps no line, mark or earlier label
 // and stays inside the plot. An optional one that finds none is left out (the legend, tooltip and table still
 // carry it). A required one ("Now", the hard-frost point) then takes the free place of the plot nearest to its
 // point, with a thin leader; in a plot without one it crosses a line (its halo keeps it legible) rather than
 // cover another label or point.
 const taken = [], plot = {l: M.left, r: width - M.right, t: M.top - 4, b: M.top + plotH};
 const crosses = box => lines.some(line => line.some(([x, y]) => x >= box.l - 2 && x <= box.r + 2 && y >= box.t - 2 && y <= box.b + 2));
 const covers = box => taken.some(o => box.l < o.r && box.r > o.l && box.t < o.b && box.b > o.t);
 const place = (attrs, rows, spots, required, near) => {
  const text = make('svg:text', {class: 'label', ...attrs});
  rows.forEach((row, i) => text.append(make('svg:tspan', {class: i ? 'sub' : null, x: 0, dy: i ? 15 : 0}, row)));
  labels.append(text);
  const at = ([x, y, anchor]) => {
   text.setAttribute('text-anchor', anchor);
   text.querySelectorAll('tspan').forEach(s => s.setAttribute('x', x));
   text.setAttribute('y', y);
   let b; try { b = text.getBBox(); } catch (e) { b = null; }
   const w = b && b.width ? b.width : Math.max(...rows.map(r => r.length)) * 7, h = 15 * rows.length;
   const l = anchor === 'end' ? x - w : anchor === 'middle' ? x - w / 2 : x;
   return {l, r: l + w, t: y - 12, b: y - 12 + h};
  };
  // How far a box sticks out of the plot (0: inside); covering a label or point weighs far more than a line.
  const outside = box => Math.max(0, plot.l - box.l) + Math.max(0, box.r - plot.r) + Math.max(0, plot.t - box.t) + Math.max(0, box.b - plot.b);
  const score = box => outside(box) * 10 + (covers(box) ? 100 : 0) + (crosses(box) ? 1 : 0);
  let best = null, size = null;
  for (const spot of spots) {
   const box = at(spot), s = score(box);
   if (s === 0) { taken.push(box); return box; }
   if (!best || s < best[0]) best = [s, 0, spot];
   size = box;
  }
  if (!required || !best) { text.remove(); return null; }
  // Every place of the plot on an 8 px grid: the lowest score, then the nearest to the point.
  const w = size.r - size.l, h = size.b - size.t;
  for (let y = plot.t + 12; y - 12 + h <= plot.b; y += 8) for (let x = plot.l + 4; x + w <= plot.r; x += 8) {
   const box = {l: x, r: x + w, t: y - 12, b: y - 12 + h}, s = score(box);
   const d = Math.hypot(Math.max(box.l - near[0], 0, near[0] - box.r), Math.max(box.t - near[1], 0, near[1] - box.b));
   if (s < best[0] || (s === best[0] && d < best[1])) best = [s, d, [x, y, 'start']];
  }
  const box = at(best[2]); taken.push(box); return box;
 };
 // A label placed away from its point gets a thin leader to it.
 const leader = (x, y, r, box) => {
  const nx = Math.min(box.r, Math.max(box.l, x)), ny = Math.min(box.b, Math.max(box.t, y)), d = Math.hypot(nx - x, ny - y);
  if (d > r + 10) marks.append(make('svg:line', {class: 'leader', x1: x + (nx - x) / d * (r + 2), y1: y + (ny - y) / d * (r + 2), x2: nx, y2: ny}));
 };
 const dot = (x, y, r) => taken.push({l: x - r, r: x + r, t: y - r, b: y + r});
 dot(px(FROST), py(used(FROST)), 6);
 if (showNow) dot(px(data.outdoor), py(nowAt), 12);
 const around = (x, y, gapX, gapY) => [[x + gapX, y - gapY, 'start'], [x + gapX, y + gapY + 12, 'start'], [x - gapX, y - gapY, 'end'],
  [x - gapX, y + gapY + 12, 'end'], [x, y - gapY - 6, 'middle'], [x, y + gapY + 18, 'middle']];
 if (showNow) {
  const x = px(data.outdoor), y = py(nowAt);
  const box = place({'data-label': 'now'}, nowRows, [...around(x, y, 14, 12), ...around(x, y, 14, 28)], true, [x, y]);
  if (box) leader(x, y, 6, box);
 }
 // The hard-frost point is the line at −10 °C for the room temperature the curve starts from (WeatherCurve), so it
 // names that room temperature, to half a degree (the line itself is drawn with the unrounded one): the setting "water temperature in hard frost" is for a 20 °C room.
 const frostAt = flow => t('frost', {room: n(Math.round(data.room * 2) / 2, 1), flow: n(flow)});
 const frostRows = [frostAt(frost)];
 if (Math.abs(gain) >= 1) frostRows.push(t(gain > 0 ? 'lower' : 'higher', {n: n(Math.abs(gain))}));
 const fx = px(FROST), fy = py(used(FROST)), upper = Math.min(fy, standard ? py(standard(FROST)) : fy, own ? py(own(FROST)) : fy);
 const frostBox = place({'data-label': 'frost'}, frostRows,
  [[fx + 10, upper - 14 - 15 * (frostRows.length - 1), 'start'], ...around(fx, fy, 10, 10), ...around(fx, fy, 10, 30)], true, [fx, fy]);
 if (frostBox) leader(fx, fy, 5, frostBox);
 // Direct labels at the cold end, where the lines are furthest apart. With the lowest there is one line, and the label of the
 // house ("Learned for your house") belongs to it.
 if (askLine) {
  const x = px(x0) + 6, y = py(askLine(x0 + 0.5)), end = px(x1) - 6, low = py(askLine(x1 - 0.5));
  // the cold end first; taken by the other words (a low flat line): the warm end, still on the line
  place({'data-label': own0 ? 'learned' : 'standard'}, [t(own0 ? solid : 'standard')],
   [[x, y - 9, 'start'], [x, y + 19, 'start'], [end, low - 9, 'end'], [end, low + 19, 'end'], [x, y - 24, 'start'], [x, y + 34, 'start']], true, [x, y]);
 }
 for (const [f, key] of [[own, 'learned'], [standard, 'standard']]) {
  if (!f) continue;
  const x = px(x0) + 6, y = py(f(x0 + 0.5));
  place({'data-label': key}, [t(key === 'learned' ? solid : key)], [[x, y - 9, 'start'], [x, y + 19, 'start']]);
 }
 // The crosshair: the nearest half degree under the pointer, or the arrow keys.
 const hair = make('svg:line', {class: 'cross', y1: M.top, y2: M.top + plotH, visibility: 'hidden'});
 const marksAt = [askLine && ['asks', askLine], own && ['learned', own], standard && ['standard', standard]].filter(Boolean);
 const dots = marksAt.map(([key]) => make('svg:circle', {class: 'point ' + key, r: 4, visibility: 'hidden'}));
 cross.append(hair, ...dots, make('svg:rect', {class: 'hit', x: M.left, y: M.top, width: width - M.left - M.right, height: plotH}));
 let at = null;
 const show = (outdoor, announce) => {
  at = keep.at = Math.min(x1, Math.max(x0, Math.round(outdoor * 2) / 2));
  const x = px(at);
  hair.setAttribute('x1', x); hair.setAttribute('x2', x); hair.setAttribute('visibility', 'visible');
  const rows = marksAt.map(([key, f], i) => {
   dots[i].setAttribute('cx', x); dots[i].setAttribute('cy', py(f(at))); dots[i].setAttribute('visibility', 'visible');
   return [key, key === 'asks' ? askAt(at) : lineAt(f)(at)]; // INFO-2 (T5): rounded up, as the Hub asks
  });
  const head = make('div', {class: 'tip-head'}, t('at', {outdoor: n(at, 1)}));
  const words = key => key === 'asks' ? t('hub_asks') : t(key === 'learned' ? solid : key);
  tip.replaceChildren(head, ...rows.map(([key, value]) => {
   const row = make('div', {class: 'tip-row'});
   row.append(make('i', {class: 'key ' + key}), make('b', {}, n(value) + ' °C'), make('span', {}, words(key)));
   return row;
  }));
  tip.hidden = false;
  const left = Math.min(width - tip.offsetWidth - 2, Math.max(2, x + (x > width / 2 ? -tip.offsetWidth - 12 : 12)));
  tip.style.transform = `translate(${left}px, ${M.top}px)`;
  if (announce) live.textContent = [head.textContent, ...rows.map(([key, value]) => words(key) + ' ' + n(value) + ' °C')].join(', ');
 };
 const hide = () => { at = keep.at = null; tip.hidden = true; hair.setAttribute('visibility', 'hidden'); dots.forEach(d => d.setAttribute('visibility', 'hidden')); };
 const outdoorAt = event => { const box = svg.getBoundingClientRect(); return x0 + ((event.clientX - box.left) / box.width * width - M.left) / (width - M.left - M.right) * (x1 - x0); };
 svg.addEventListener('pointermove', e => show(outdoorAt(e)));
 svg.addEventListener('pointerdown', e => show(outdoorAt(e)));
 svg.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') hide(); });
 svg.addEventListener('focus', () => { keep.focus = true; show(at ?? data.outdoor ?? 0, true); });
 // Leaving the chart hides the crosshair; a redraw that replaces this chart does not.
 svg.addEventListener('blur', () => { if (svg.isConnected) { keep.focus = false; hide(); } });
 svg.addEventListener('keydown', e => {
  const step = {ArrowLeft: -1, ArrowRight: 1, ArrowDown: -1, ArrowUp: 1}[e.key];
  if (step) { e.preventDefault(); show((at ?? data.outdoor ?? 0) + step * (e.shiftKey ? 5 : 1), true); }
  else if (e.key === 'Home' || e.key === 'End') { e.preventDefault(); show(e.key === 'Home' ? x0 : x1, true); }
  else if (e.key === 'Escape') hide();
 });
 // The chart's accessible name: what it shows, in one sentence per line.
 const name = [t('title')];
 if (askLine) name.push(t('hub_asks') + ': ' + frostAt(frost));
 if (standard) name.push(t('standard') + ': ' + frostAt(lineAt(standard)(FROST)));
 if (own) name.push(t(solid) + ': ' + frostAt(lineAt(own)(FROST)));
 if (showNow) name.push(t('now') + ': ' + nowRows.join(', '));
 svg.setAttribute('aria-label', name.join('. '));
 // A redraw keeps what the viewer had: the crosshair where it was, the keyboard focus on the chart.
 if (refocus) svg.focus({preventScroll: true});
 if (was !== null) show(was);
 // Beside the limit, while it does not decide: one sentence says what the water is now when the line of the house is what is asked.
 const nowLine = !why && limitKey !== null && data.outdoor !== null && (asking || would !== null) && !SOURCE_TEXT[data.source] && idle !== null
  && Math.round(base) === idle && up(house(data.outdoor)) >= data.lowest
  ? t(asking ? 'now_line' : 'now_line_would', {flow: n(Math.round(base)), outdoor: n(data.outdoor, 1)}) : '';
 return {standard, own, frost, gain, x0, x1, solid, house, askLine, askAt, lineAt, why, nowLine, rooms, reason: showNow && !unknown && data.reason ? t(data.reason) : '', floorCap,
  capSaid: floorCap !== null && showNow && nowRows.includes(t('floor_cap', {c: n(floorCap)}))};
}

function table(model, t, n) {
 const box = make('details', {class: 'values'}), body = make('table');
 box.append(make('summary', {}, t('values')), body);
 const head = make('tr');
 head.append(make('th', {scope: 'col'}, t('outside')));
 // CURVE-1 (C5): with the lowest, both columns: the line of the house and what the Hub asks.
 if (model.askLine) head.append(make('th', {scope: 'col'}, t('hub_asks')));
 else for (const key of ['standard', 'learned']) if (model[key === 'learned' ? 'own' : 'standard']) head.append(make('th', {scope: 'col'}, t(key === 'learned' ? model.solid : key)));
 body.append(head);
 for (let v = Math.ceil(model.x0 / 5) * 5; v <= model.x1; v += 5) {
  const row = make('tr');
  row.append(make('td', {}, n(v) + ' °C'));
  // INFO-2 (T5): rounded up, as the Hub asks
  for (const f of model.askLine ? [model.askAt] : [model.standard && model.lineAt(model.standard), model.own && model.lineAt(model.own)])
   if (f) row.append(make('td', {}, n(f(v)) + ' °C'));
  body.append(row);
 }
 return box;
}

// A number as text with a true minus sign; one that rounds to zero is "0", never "−0" (−0.04 °C at no decimals).
const plainNumber = (value, lang, digits) => value.toLocaleString(lang, {maximumFractionDigits: digits, minimumFractionDigits: 0, useGrouping: false})
 .replace(/^-(?=0(?:[.,]0*)?$)/, '').replace('-', '−');
class OpenThermostatCard extends HTMLElement {
 constructor() { super(); this.attachShadow({mode: 'open'}); this._key = null; }
 setConfig(config) {
  if (!config || typeof config.entity !== 'string' || !config.entity.startsWith('sensor.')) throw new Error(this.constructor.configError);
  this._config = config; this._key = null;
  if (this._hass) this.render();
 }
 set hass(hass) {
  this._hass = hass;
  // Only a new state, language or theme redraws; Home Assistant sets hass on every change in the house.
  const st = hass?.states?.[this._config?.entity], key = [st, locale(hass), darkOf(hass), this.trial(), this.cannotKnow(), this.readingsLost()];
  if (this._key && key.every((v, i) => v === this._key[i])) return;
  this._key = key; this.render();
 }
 getGridOptions() { return {columns: 12, min_columns: 6}; }
 // HA 1.0.1: the trial run, or active control before the takeover is confirmed (the heat request's mode and control,
 // config ``request``): the E32 asks the boiler nothing, so the curve card says what it would ask (as the house card).
 trial() {
  const a = this._config?.request ? this._hass?.states?.[this._config.request]?.attributes : null;
  return !!a && (a.mode === 'shadow' || a.control === 'awaiting_confirmation');
 }
 // Every reading lost and nothing sent (the heat request's control and sent_flow_c).
 readingsLost() {
  const a = this._config?.request ? this._hass?.states?.[this._config.request]?.attributes : null;
  return !!a && a.control === 'stopped_measurement_lost' && !(a.sent_flow_c > 0);
 }
 // S6 point 20: the heat request says the Hub cannot know what follows.
 cannotKnow() {
  const id = this._config?.request;
  return !!id && this._hass?.states?.[id]?.attributes?.warm_up_says === 'none';
 }
 // A text of the integration's translations, its {placeholders} filled; English when Home Assistant has none.
 text(base, fallback, key, values = {}) {
  let text = '';
  try { text = this._hass?.localize?.(PREFIX + base + key, values) || ''; } catch (e) { text = ''; }
  return typeof text === 'string' && text ? text : fallback[key].replace(/\{(\w+)\}/g, (all, k) => k in values ? values[k] : all);
 }
 // A number in the viewer's language, with a real minus sign.
 number(value, digits = 0) {
  return plainNumber(value, locale(this._hass), digits);
 }
 frame(style) {
  theme(this, this._hass);
  const card = make('ha-card', darkOf(this._hass) ? {class: 'dark'} : {});
  this.shadowRoot.replaceChildren(make('style', {}, style), card);
  return card;
 }
 missing(card, config, st) {
  if (st) return false;
  const text = this._hass.localize?.('ui.panel.lovelace.warning.entity_not_found', {entity: config.entity}) || 'Entity not available: ' + config.entity;
  card.append(make('p', {class: 'muted'}, text));
  return true;
 }
}

class OpenThermostatHeatingCurve extends OpenThermostatCard {
 static configError = 'This card needs the "Water temperature by weather compensation" sensor of Emthera (entity: sensor.…); the Emthera dashboard adds it for you.';
 constructor() { super(); this._resize = null; this._width = 0; this._keep = {at: null, focus: false}; }
 getCardSize() { return 6; }
 disconnectedCallback() { this._resize?.disconnect(); this._resize = null; }
 render() {
  const hass = this._hass, config = this._config;
  if (!hass || !config) return;
  const trial = this.trial();
  const t = (key, values) => key.startsWith('source:') ? this.text('flow_source.state.', SOURCE_TEXT, key.slice(7), values)
   : this.text('flow_curve.state_attributes.chart.state.', CURVE_TEXT, key, values);
  const n = (v, d) => this.number(v, d);
  const card = this.frame(CURVE_STYLE), st = hass.states?.[config.entity];
  // show_name: false where a heading above the card already says it (the Learning view's own section, rc.5).
  if (config.show_name !== false) card.append(make('h2', {}, config.name || t('title')));
  if (this.missing(card, config, st)) return;
  // Everything in °C from the attributes, never from the state (Home Assistant converts that on an imperial system).
  const a = st.attributes || {}, slope = numeric(a.slope), usable = slope !== null && slope > 0;
  const data = {standardSlope: numeric(a.standard_slope) ?? (a.slope_source === 'design' && usable ? slope : null), slope,
   room: numeric(a.room_c) ?? 20, low: numeric(a.minimum_flow_c), high: numeric(a.maximum_flow_c), outdoor: numeric(a.outdoor_c),
   base: numeric(a.base_c), now: numeric(a.flow_c), house: a.slope_source === 'house',
   // CURVE-1: the lowest water temperature in effect and what the Hub asks (null from a Hub that does not send them)
   lowest: numeric(a.lowest_flow_c), lowestSource: typeof a.lowest_flow_source === 'string' ? a.lowest_flow_source : null,
   lowestAutomatic: typeof a.lowest_flow_automatic === 'boolean' ? a.lowest_flow_automatic : null,
   asks: numeric(a.asks_c), source: typeof a.asks_source === 'string' ? a.asks_source : null,
   // INFO-2: what the Hub would ask while it asks the boiler nothing, the learned ceiling that holds the request; the trial run
   would: numeric(a.would_c), held: numeric(a.held_c), trial, none: this.cannotKnow(), lost: this.readingsLost(),
   // klein 5 (H1): a floor circuit's bound in force (only a Hub from 1.4.14 sends it)
   reason: a.source_reason === 'no_reading' ? (a.reading_new === true ? 'reason_reading_new' : 'reason_no_reading') : '', circuit: numeric(a.circuit_cap_c), steadyAbove: a.circuit_steady_above === true, boilerMin: numeric(a.boiler_minimum_flow_c),
   learned: (a.slope_source === 'learned' || a.slope_source === 'house') && usable};
  if (data.standardSlope === null && !data.learned) { card.append(make('p', {class: 'muted'}, t('waiting'))); return; }
  const legend = make('ul', {class: 'legend'});
  const key = (cls, label) => { const li = make('li', {'data-key': cls}); li.append(make('i', {class: 'key ' + cls}), label); legend.append(li); };
  // 1.4.10: one line: what the Hub asks, which is the line of the house; the chart labels it with the words of the house.
  key('asks', t('hub_asks'));
  if (data.outdoor !== null && !data.lost) key('now', t('now'));
  const plot = make('div', {class: 'plot'});
  const whyBox = make('p', {class: 'why', 'data-why': '', hidden: ''}), roomsBox = make('p', {class: 'why', 'data-rooms': '', hidden: ''}), reasonBox = make('p', {class: 'why', 'data-reason': '', hidden: ''});
  card.append(legend, plot, reasonBox, roomsBox, whyBox);
  // 1.4.3: the steepness of the line in use in one sentence (learned, estimated from the house, or the standard one).
  const steep = data.learned ? data.slope : data.standardSlope;
  if (steep !== null && steep > 0)
   card.append(make('p', {class: 'slope', 'data-slope': data.learned ? (data.house ? 'house' : 'learned') : 'standard'},
    t(data.learned ? (data.house ? 'slope_house' : 'slope_learned') : 'slope_standard', {s: n(steep, 2)})));
  card.append(make('p', {class: 'caption'}, t('caption')));
  if (a.state === 'advice') card.append(make('p', {class: 'note'}, t('off')));
  // WP14: the update made the Hub start again from the standard line; one sentence, no number, only while the Hub says so.
  if (a.started_again === true) card.append(make('p', {class: 'note', 'data-started-again': ''}, t('started_again')));
  const draw = () => {
   this._width = plot.clientWidth;
   const model = drawCurve(plot, data, t, n, this._keep), old = card.querySelector('details.values'), values = table(model, t, n);
   whyBox.textContent = model.why || model.nowLine; whyBox.hidden = !(model.why || model.nowLine);
   roomsBox.textContent = model.rooms; roomsBox.hidden = !model.rooms;
   reasonBox.textContent = model.reason; reasonBox.hidden = !model.reason;
   values.open = !!old?.open; // an open table stays open over a new width
   card.querySelector('[data-bound]')?.remove();
   old?.remove();
   card.append(values);
   // klein 5 (H1): under the table, as on the Hub's page: the floor circuit's bound the line and the column stop at.
   // Text round 1.4.14: only when the chart does not say it already.
   if (model.floorCap !== null && !model.capSaid) card.append(make('p', {class: 'note', 'data-bound': ''}, t('floor_cap', {c: n(model.floorCap)})));
  };
  draw();
  // Drawn at the card's own width, so the text stays 12 px on a phone; again when the width changes.
  this._resize?.disconnect();
  if (typeof ResizeObserver === 'function') {
   this._resize = new ResizeObserver(() => { if (plot.isConnected && Math.abs(plot.clientWidth - this._width) > 2) draw(); });
   this._resize.observe(plot);
  }
 }
}

class OpenThermostatKnowledge extends OpenThermostatCard {
 static configError = 'This card needs the Knowledge sensor of Emthera (entity: sensor.…); the Emthera dashboard adds it for you.';
 getCardSize() { return 3; }
 render() {
  const hass = this._hass, config = this._config;
  if (!hass || !config) return;
  const t = (key, values) => this.text('knowledge.state_attributes.card.state.', KNOWLEDGE_TEXT, key, values);
  const card = this.frame(KNOWLEDGE_STYLE), st = hass.states?.[config.entity];
  if (this.missing(card, config, st)) return;
  const pct = numeric(st.state), a = st.attributes || {};
  const missing = Array.isArray(a.missing) ? a.missing.filter(s => typeof s === 'string' && s) : [];
  const more = Number.isInteger(a.more) && a.more > 0 ? a.more : 0, open = missing.length > 0 || more > 0;
  // One story on the card (rc.7): while something is still to learn the figure stays below 100 % (a rounded 99.6 % read
  // as "100 %" over a list of what it still learns), and "learned everything" only at 100 % with nothing left. Then
  // that line says it all, so the hint that it learns while the heating runs is left out; learning never ends: it keeps
  // checking as the seasons change.
  let share = pct === null ? null : Math.min(100, Math.max(0, pct));
  if (share !== null && (open || share < 100)) share = Math.min(99, share);
  const complete = share === 100 && !open;
  const head = make('div', {class: 'head'}), words = make('div');
  // The headline beside the ring says the figure ("The E32 knows your home: 62 %", the owner's sketch, rc.5).
  words.append(make('h2', {}, config.name || (share === null ? t('title') : t('ring', {pct: this.number(share)}))));
  if (!complete) words.append(make('p', {class: 'muted'}, pct === null ? t('waiting') : t('hint')));
  if (pct !== null) {
   const r = 30, length = 2 * Math.PI * r;
   const ring = make('svg:svg', {class: 'ring', viewBox: '0 0 72 72', role: 'img', 'aria-label': t('ring', {pct: this.number(share)})});
   ring.append(make('svg:circle', {class: 'track', cx: 36, cy: 36, r, fill: 'none', 'stroke-width': 7}));
   if (share > 0) ring.append(make('svg:circle', {class: 'fill', cx: 36, cy: 36, r, fill: 'none', 'stroke-width': 7, 'stroke-linecap': 'round',
    'stroke-dasharray': `${(share / 100 * length).toFixed(2)} ${length.toFixed(2)}`, transform: 'rotate(-90 36 36)'}));
   ring.append(make('svg:text', {x: 36, y: 41.5, 'text-anchor': 'middle'}, this.number(share) + ' %'));
   head.append(ring);
  }
  head.append(words);
  card.append(head);
  if (pct === null) return;
  if (complete) card.append(make('p', {class: 'done'}, t('done')));
  // 1.4.3: the learning path (insight.knowledge_path): learned parts green with a check, parts it still learns amber with
  // a clock and what they still need; a part Home Assistant cannot tell about ("unknown") has no label, never a check.
  const path = (Array.isArray(a.path) ? a.path : []).filter(p => p && typeof p.name === 'string' && p.name
   && (p.state === 'learned' || p.state === 'busy'));
  if (!path.length) return;
  const list = make('ul', {class: 'path', 'aria-label': t('path')});
  for (const state of ['learned', 'busy']) for (const part of path.filter(p => p.state === state)) {
   const detail = typeof part.detail === 'string' && part.detail ? part.detail : '';
   const label = part.name + (detail ? ' · ' + detail : ''), box = make('span', {class: 'ic', 'aria-hidden': 'true'});
   const svg = make('svg:svg', {viewBox: '0 0 24 24', focusable: 'false'});
   svg.append(make('svg:path', {d: PATH_ICONS[state === 'learned' ? 'check' : 'clock-outline'], fill: 'currentColor'}));
   box.append(svg);
   const chip = make('li', {class: 'chip ' + state, 'data-key': typeof part.key === 'string' ? part.key : null, 'data-state': state,
    title: label, 'aria-label': t(state, {name: label})});
   chip.append(box, make('span', {}, label));
   list.append(chip);
  }
  card.append(list);
 }
}

// 1.4.3 (design 4.2 item 3): what the E32 learned from the boiler, as tiles, under the curve on the Learning view.
// Config: boiler (the Boiler response sensor), learned (the learned overview), curve (its outdoor temperature for the
// band), smart (the Smart warm-up switch). Only Home Assistant's states; only tiles with a value.
class OpenThermostatBoilerLearned extends HTMLElement {
 constructor() { super(); this.attachShadow({mode: 'open'}); this._key = null; }
 setConfig(config) {
  const id = value => typeof value === 'string' && value.startsWith('sensor.') ? value : null;
  if (!config || !id(config.boiler)) throw new Error('This card needs the "Boiler response" sensor of Emthera (boiler: sensor.…); the Emthera dashboard adds it for you.');
  this._config = {boiler: config.boiler, learned: id(config.learned), curve: id(config.curve),
   smart: typeof config.smart === 'string' ? config.smart : null, request: id(config.request)};
  this._key = null;
  if (this._hass) this.render();
 }
 set hass(hass) {
  this._hass = hass;
  if (!this._config) return;
  const c = this._config, key = [c.boiler, c.learned, c.curve, c.smart, c.request].map(id => id && hass?.states?.[id]).concat([locale(hass), darkOf(hass)]);
  if (this._key && key.every((v, i) => v === this._key[i])) return;
  this._key = key; this.render();
 }
 getCardSize() { return 2; }
 getGridOptions() { return {columns: 12, min_columns: 6}; }
 words(key, values = {}) {
  const table = BOILER_TEXT[/^nl\b/.test(locale(this._hass)) ? 'nl' : 'en'];
  return String(table[key] ?? BOILER_TEXT.en[key]).replace(/\{(\w+)\}/g, (all, k) => k in values ? values[k] : all);
 }
 number(value, digits = 0) {
  return plainNumber(value, locale(this._hass), digits);
 }
 render() {
  const hass = this._hass, c = this._config;
  if (!hass || !c) return;
  if (darkOf(hass)) this.setAttribute('data-theme', 'dark'); else this.removeAttribute('data-theme');
  const st = id => (id ? hass.states?.[id] : null) || null, ok = s => !!s && !['unknown', 'unavailable', ''].includes(s.state);
  const boiler = st(c.boiler), learned = st(c.learned), b = ok(boiler) ? boiler.attributes || {} : {}, l = ok(learned) ? learned.attributes || {} : {};
  const deg = v => this.number(Math.round(v)) + ' °C', tiles = [];
  const tile = (key, value, label) => {
   const box = make('div', {class: 'tile', 'data-fact': key, title: label});
   box.append(make('p', {class: 'value'}, value), make('p', {class: 'label'}, label));
   tiles.push(box);
  };
  const ceiling = numeric(b.ceiling_c);
  if (ok(boiler) && boiler.state === 'learned' && ceiling !== null) {
   // The outdoor band the ceiling belongs to (BoilerResponse: 5 K bands from −10 °C, below −5 and from 15 °C open).
   const o = numeric(st(c.curve)?.attributes?.outdoor_c), k = o === null ? null : Math.min(5, Math.max(0, Math.floor((o + 10) / 5)));
   const when = k === null ? this.words('band_none') : k === 0 ? this.words('band_low', {high: this.number(-5)})
    : k === 5 ? this.words('band_high', {low: this.number(15)}) : this.words('band', {low: this.number(-10 + 5 * k), high: this.number(-5 + 5 * k)});
   const off = st(c.smart)?.state === 'off';
   // S6 point 16: conditional all the way while the Hub only would (the heat request's warm_up_says); point 18: when it
   // cannot know, only the boiler's own fact.
   const says = st(c.request)?.attributes?.warm_up_says;
   const key = says === 'none' ? 'ceiling_none' : (off ? 'ceiling_off' : 'ceiling') + (says === 'would' ? '_would' : '');
   tile('ceiling', deg(ceiling + HELD_ABOVE_CEILING_C), this.words(key, {when, asks: deg(ceiling)}));
  }
  const rest = numeric(b.rest_min);
  if (ok(boiler) && boiler.state === 'learned' && rest !== null && rest > 0)
   tile('rest', this.words('min', {n: this.number(Math.max(1, Math.round(rest)))}), this.words('rest'));
  const steady = numeric(l.steady_burn_floor_c), start = numeric(l.boiler_minimum_flow_c);
  if (steady !== null) tile('steady', deg(steady), this.words('steady'));
  if (start !== null) tile('start', deg(start), this.words('start'));
  const sentence = ok(boiler) && boiler.state !== 'learned' && typeof b.sentence === 'string' ? b.sentence : '';
  const card = make('ha-card', darkOf(hass) ? {class: 'dark'} : {}), wrap = make('div', {class: 'wrap'});
  card.append(wrap);
  if (sentence) wrap.append(make('p', {class: 'sentence', 'data-sentence': ''}, sentence));
  // 1.4.14 (shorter screen texts): the figure on its own line, the explanation behind one tap, as the Hub page has them.
  if (sentence && typeof b.figure === 'string') wrap.append(make('p', {class: 'sentence', 'data-figure': ''}, b.figure));
  if (sentence && typeof b.explanation === 'string') {
   const why = make('details', {'data-why': ''});
   why.append(make('summary', {}, this.words('explanation')), make('p', {class: 'sentence'}, b.explanation));
   wrap.append(why);
  }
  if (tiles.length) {
   const grid = make('div', {class: 'tiles'});
   grid.style.setProperty('--n', Math.min(4, tiles.length));
   grid.append(...tiles);
   wrap.append(grid);
  }
  // Nothing to show: no card at all (the section's other card, the curve, stands alone).
  this.style.display = sentence || tiles.length ? '' : 'none';
  this.shadowRoot.replaceChildren(make('style', {}, BOILER_STYLE), card);
 }
}
// Other dashboard cards (HACS resources) may later replace window.customElements with a scoped-registry
// polyfill whose get() does not see elements defined before it; Home Assistant then reports "Custom element
// doesn't exist". So: define now, and again (a fresh subclass) whenever the registry in use lacks the element.
// Never throws. (The same guard as e32-week-card.js and room-status-card.js.)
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
ensureDefined('openthermostat-heating-curve', OpenThermostatHeatingCurve);
ensureDefined('openthermostat-knowledge', OpenThermostatKnowledge);
ensureDefined('openthermostat-boiler-learned', OpenThermostatBoilerLearned);
window.customCards = window.customCards || [];
for (const [type, name, description] of [
 ['openthermostat-heating-curve', 'Emthera heating curve', 'Water temperature by outside temperature: the standard line, the one learned for your house and now.'],
 ['openthermostat-knowledge', 'Emthera knowledge', 'How much the Hub knows about your home, and what it still learns.'],
 ['openthermostat-boiler-learned', 'Emthera boiler learned', 'What the Hub learned from your boiler, as figures.']])
 if (!window.customCards.some(c => c.type === type)) window.customCards.push({type, name, description});
