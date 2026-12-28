/* The Overview's "Heating now" card (OpenThermostat 1.4.12): the drawing of the Hub's Overview, in Home Assistant.

   One wide card under the house card (dashboard.py, room_overview.WARMTH_CARD_TYPE): the boiler (what it does, its power,
   EMS or OpenTherm), the water to the heating and back, the manifolds with what they report, and the rooms under FLOOR and
   RADIATORS with their short state, temperature and target. K2 (1.4.13): a room with floor heating on no manifold (the config's
   room "floor": true, from the plan) hangs under FLOOR HEATING, as on the Hub; a room without a kind as before. A line is lit when a room asks for heat and the boiler burns
   for heating, never for hot water: the rule of the Hub, because the drawing is the Hub's own function.

   ONE drawing, ONE source: the function that draws is data/html/warmth-drawing.js of the Hub, copied in below by
   scripts/generate_warmth_card.py (--check fails when the copy differs), and so are the Dutch words, which are the Hub's
   own catalogue words. This file only says what Home Assistant knows: it makes the drawing's model from the states of the
   entities in the card's config, in the colours of Home Assistant (light and dark), and draws the wide drawing or the
   phone drawing by the width of the card, not of the window.

   Only Home Assistant is read, the states of the entities in the card's config. A part that does not report is a dash or
   its warning words, never an old number: a state that is unavailable or unknown is no number. The tap on a room opens
   what the room's status card opens (its Reason sensor); the boiler and the manifold open their place in the dashboard.
   Nothing here talks to a Hub. The valve of a manifold is its Valve open sensor: "valve open N %", or the warning words
   when the valve does not report, never an old stand; without that sensor (an older Hub) the line is not there. */
// BEGIN GENERATED WARMTH DRAWING: scripts/generate_warmth_card.py from data/html/warmth-drawing.js (never edit by hand; --check fails on drift)
// "Heating now", the drawing of the Overview, as one pure function: WarmthDrawing.draw(model, env) gives the HTML, WarmthDrawing.css its rules. It reads no page and no global; a script copies this file into the Home Assistant integration.
// model: {view: 'both'|'wide'|'phone', link: 'EMS'|'OpenTherm', boiler: {known, burning, heating, hot, power, flow, back, heard}, manifolds: [{name, rooms: [id], lines: [{text, warn}]}] (0 to 2),
//   rooms: [{id, name, say, full, temp, goal, demand, floor}] (words and numbers as the page says them; a room in no manifold hangs under FLOOR HEATING when its kind is floor heating (floor: true), else under RADIATORS), links: {boiler, manifold: [href, page], room: id => [href, page]} (optional)}
// env: {t: English words -> words, locale}. A line is lit when the room asks (demand) and the boiler burns for heating (boiler.heating), never for hot water. Colours it needs, as CSS variables:
//   --ot-text --ot-muted --ot-faint --ot-surface --ot-border --ot-field --ot-ov-glow --d-heat --d-info --d-ok --d-warn --ot-fs-note
(function (root) {
'use strict';
const ICONS = {flame: 'M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 1-9z', pump: 'M12 12m-8 0a8 8 0 1 0 16 0a8 8 0 1 0-16 0M10 8l6 4-6 4z'};
const CSS = `.ov-hh{padding:0 6px 4px}.ov-hh h2{margin:0;font-size:21px}.ov-hn{margin:4px 6px 0;font-size:var(--ot-fs-note)}.has-missing .ov-hn{display:none}
.ov-draw{display:block;width:100%;height:auto}.ov-draw text{fill:var(--ot-text);font-family:inherit}
.ov-draw .ov-i{width:20px;height:20px;flex:none;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.ov-draw .ts.warn{fill:var(--d-warn);font-weight:600}
.ov-draw .tn{font-size:18px;font-weight:600}.ov-draw .tt{font-size:28px;font-weight:600;letter-spacing:-.02em}.ov-draw .ts{font-size:var(--ot-fs-note);fill:var(--ot-muted)}.ov-draw .tl{font-size:var(--ot-fs-note);font-weight:600;letter-spacing:.08em;fill:var(--ot-muted)}.ov-draw .tp{font-size:var(--ot-fs-note);font-weight:600}
.ov-pp{display:none}@media (max-width:640px){.ov-pw{display:none}.ov-pp{display:block}.ov-pp .ts,.ov-pp .tl,.ov-pp .tp{font-size:16px}}
.ov-pipe{fill:none;stroke:color-mix(in srgb,var(--ot-faint) 38%,var(--ot-surface));stroke-width:7;stroke-linecap:round;stroke-linejoin:round}.ov-pipe.on{stroke:var(--ot-ov-glow)}.ov-pipe.on.ret{stroke:var(--d-info)}
.ov-glows{opacity:.16}.ov-glow{fill:none;stroke:var(--ot-ov-glow);stroke-width:18;stroke-linecap:round;stroke-linejoin:round}.ov-glow.ret{stroke:var(--d-info)}
.ov-flow{fill:none;stroke:#fff;stroke-opacity:.8;stroke-width:2.4;stroke-dasharray:3 17;stroke-linecap:round;stroke-linejoin:round;animation:ov-fl 1.8s linear infinite}@keyframes ov-fl{to{stroke-dashoffset:-20}}
.ov-node{cursor:pointer}.ov-node rect.nb{fill:var(--ot-surface);stroke:var(--ot-border);stroke-width:1.5}.ov-node:hover rect.nb,.ov-node:focus-visible rect.nb{stroke:var(--ot-field)}.ov-node.hot rect.nb{stroke:var(--ot-ov-glow);fill:color-mix(in srgb,var(--ot-ov-glow) 8%,var(--ot-surface))}.ov-node:focus-visible{outline:none}
.ov-node .ov-i{color:var(--ot-muted)}.ov-node .fl{color:var(--d-heat)}.ov-draw .bt{fill:color-mix(in srgb,var(--ot-faint) 40%,var(--ot-surface))}.ov-draw .bf{fill:var(--d-heat)}.ov-draw .pill{fill:var(--ot-surface);stroke:var(--ot-border);stroke-width:1.2}
@media (prefers-reduced-motion:reduce){.ov-flow{animation:none;stroke-dasharray:none;stroke-opacity:0}}`;

const esc = v => String(v == null ? '' : v).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const fill = (text, values) => Object.keys(values).reduce((t, k) => t.split('{' + k + '}').join(values[k]), text);
const cutText = (text, n) => text.length > n ? text.slice(0, n - 1) + '…' : text;
const pipeLayers = pipes => { const on = pipes.filter(p => p[1]), off = pipes.filter(p => !p[1]), c = p => p[2] || '', one = (cls, p) => '<path class="' + cls + c(p) + '" d="' + p[0] + '"/>'; return (on.length ? '<g class="ov-glows">' + on.map(p => one('ov-glow ', p)).join('') + '</g>' : '') + off.map(p => one('ov-pipe ', p)).join('') + on.map(p => one('ov-pipe on ', p)).join('') + on.map(p => '<path class="ov-flow" d="' + p[0] + '"/>').join(''); };
// a rail at x with its root at y0 and taps at pts [{y, lit}]: one piece between two neighbouring taps, lit when a lit tap lies beyond it (seen from the root); every piece is drawn once, so nothing lies on top of anything
const rail = (x, y0, pts, cls) => { const ys = [...new Set([y0].concat(pts.map(q => q.y)))].sort((a, b) => a - b), out = []; for (let i = 0; i + 1 < ys.length; i++) { const a = ys[i], b = ys[i + 1]; out.push(['M' + x + ' ' + a + 'V' + b, pts.some(q => q.lit && (b <= y0 ? q.y <= a : q.y >= b)), cls]); } return out; };
const pillText = (x, y, w, t, h) => '<rect class="pill" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + h / 2 + '"/><text class="tp" x="' + (x + w / 2) + '" y="' + (y + h / 2 + 5) + '" text-anchor="middle">' + esc(t) + '</text>';
const glyph = (name, cls, x, y, size) => '<svg class="ov-i' + (cls ? ' ' + cls : '') + '" x="' + x + '" y="' + y + '" width="' + size + '" height="' + size + '" viewBox="0 0 24 24"><path d="' + ICONS[name] + '"/></svg>';
const node = (href, page, label, hot, inner, extra) => '<a class="ov-node' + (hot ? ' hot' : '') + '" href="' + href + '"' + (page ? ' data-page="' + page + '"' : '') + (extra || '') + ' aria-label="' + esc(label) + '"><title>' + esc(label) + '</title>' + inner + '</a>';

function draw(model, env) {
  const m = model || {}, e = env || {}, uiText = typeof e.t === 'function' ? e.t : x => x;
  const rooms = Array.isArray(m.rooms) ? m.rooms : [], boiler = m.boiler || {}, link = m.link || '', view = m.view === 'wide' || m.view === 'phone' ? m.view : 'both';
  if (!rooms.length) return '';
  const fx = (v, d) => v.toLocaleString(e.locale, {minimumFractionDigits: d == null ? 1 : d, maximumFractionDigits: d == null ? 1 : d, useGrouping: false});
  const water = (v, own) => own ? v.toLocaleString(e.locale, {maximumFractionDigits: 1, useGrouping: false}) : fx(v, 0), mark = own => own ? ' *' : '';   // own sensor
  const hrefs = Object.assign({boiler: ['#boiler', 'boiler_test'], manifold: ['#heating/manifold', 'heat_manifold'], room: id => ['#room/' + encodeURIComponent(id), '']}, m.links || {});
  const lit = r => boiler.heating && r.demand, any = rooms.some(lit), burning = boiler.burning;
  // each manifold has its own block, its own lines and its own rooms (a room hangs on one manifold)
  const taken = new Set(); let groups = (Array.isArray(m.manifolds) ? m.manifolds : []).map(mf => { const rs = rooms.filter(r => mf.rooms.includes(r.id) && !taken.has(r.id)); rs.forEach(r => taken.add(r.id)); return {m: mf, rs: rs, lines: Array.isArray(mf.lines) ? mf.lines : []}; }).filter(g => g.rs.length);
  // floor heating and no manifold of the Hub: the rooms still hang on a block "Manifold" that shows only its name (what the Hub knows of it: nothing)
  if (!groups.length) { const lf = rooms.filter(r => r.floor === true); if (lf.length) { lf.forEach(r => taken.add(r.id)); groups = [{m: {name: uiText("Manifold"), rooms: lf.map(r => r.id)}, rs: lf, lines: []}]; } }
  const fl = groups.flatMap(g => g.rs), loose = rooms.filter(r => !taken.has(r.id)), ff = loose.filter(r => r.floor === true), rad = loose.filter(r => r.floor !== true), flat = ff.concat(rad);
  // 1.4.14 (C4): one name for floor heating, drawn once: over the manifolds' floor rooms (also over the block "Manifold" made for floor rooms without one); loose floor rooms next to a manifold of the Hub hang under the same heading, so only they and the radiators ask for a heading here
  const headings = [uiText("FLOOR HEATING"), uiText("RADIATORS")];   // the rooms on no manifold: floor heating first, then radiators; a heading only when it has rooms
  const roomNode = (r, x, y, w, h, ph) => {
    const goal = r.goal || '', cw = ph ? 8.2 : 8.4, room = Math.max(6, Math.floor((w - (ph ? 14 : 18) - 16 - goal.length * (ph ? 7.6 : 7.7) - 20) / cw)), temp = typeof r.temp === 'number' ? r.temp : null, [href, page] = hrefs.room(r.id);   // the state never runs into "target": at least a hand of space between them
    return node(href, page, r.name + ', ' + r.full + (temp !== null ? ', ' + fx(temp) + ' °C' : '') + (goal ? ', ' + goal : ''), lit(r),
    '<rect class="nb" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/><text class="tn" x="' + (x + (ph ? 14 : 18)) + '" y="' + (y + (ph ? 23 : 25)) + '"' + (ph ? ' style="font-size:16px"' : '') + '>' + esc(cutText(r.name, ph ? 17 : 16)) + '</text>' +
    '<text class="ts" x="' + (x + (ph ? 14 : 18)) + '" y="' + (y + (ph ? 43 : 46)) + '"' + (ph && r.say.length > 11 && goal.length > 12 ? ' style="letter-spacing:-.04em"' : '') + '>' + esc(cutText(r.say, Math.min(ph ? 15 : 17, room))) + '</text>' + (temp !== null ? '<text class="tt" x="' + (x + w - 16) + '" y="' + (y + (ph ? 29 : 31)) + '" text-anchor="end"' + (ph ? ' style="font-size:24px"' : '') + '>' + esc(fx(temp)) + '°</text>' : '') +
    (goal ? '<text class="ts tg" x="' + (x + w - 16) + '" y="' + (y + (ph ? 47 : 51)) + '" text-anchor="end">' + esc(goal) + '</text>' : ''), ' data-room-node="' + esc(r.id) + '"');
  };
  const num = v => typeof v === 'number' && Number.isFinite(v) ? v : null, flow = num(boiler.flow), back = num(boiler.back), pw = num(boiler.power);
  const boilerNode = (x, y, w, h, ph) => {
    const bw = w - 40, power = pw !== null && burning ? Math.min(100, Math.round(pw)) : null;
    const sub = !boiler.known ? '' : power !== null ? fill(uiText("burning at {n} %"), {n: power}) : boiler.hot ? uiText("Burning for hot water") : burning ? uiText("Burning") : uiText("Not burning");
    return node(hrefs.boiler[0], hrefs.boiler[1], uiText("Boiler") + (sub ? ', ' + sub : ''), any, '<rect class="nb" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16"/>' + glyph('flame', 'fl', x + 16, y + (ph ? 8 : 14), 30) +
      '<text class="tn" x="' + (x + 58) + '" y="' + (y + (ph ? 30 : 36)) + '" style="font-size:20px">' + esc(uiText("Boiler")) + '</text>' + (sub ? '<text class="ts" x="' + (x + 20) + '" y="' + (y + (ph ? 54 : h - 72)) + '">' + esc(sub) + '</text>' : '') +
      (power !== null ? '<rect class="bt" x="' + (x + 20) + '" y="' + (y + (ph ? 62 : h - 60)) + '" width="' + bw + '" height="8" rx="4"/><rect class="bf" x="' + (x + 20) + '" y="' + (y + (ph ? 62 : h - 60)) + '" width="' + bw * power / 100 + '" height="8" rx="4"/>' : '') +
      (ph || !boiler.heard ? '' : '<text class="ts" x="' + (x + 20) + '" y="' + (y + h - 24) + '">' + esc(link) + '</text><circle cx="' + (x + w - 26) + '" cy="' + (y + 31) + '" r="5" fill="var(--d-ok)"/>'));
  };
  const lp = ph => ph ? 19 : 22, nodeH = (g, ph) => g.lines.length ? 46 + lp(ph) * g.lines.length : 56;
  // the block of a manifold: its name, then one line for each part that is chosen (probe, valve, plug), in a warning colour when the part does not report
  const manifoldNode = (g, x, y, w, ph) => { const h = nodeH(g, ph), n = g.lines.length;
    return node(hrefs.manifold[0], hrefs.manifold[1], g.m.name + (n ? ', ' + g.lines.map(l => l.text).join(', ') : ''), g.rs.some(lit), '<rect class="nb" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16"/>' + glyph('pump', '', x + 16, y + (n ? 10 : h / 2 - 13), 26) + '<text class="tn" x="' + (x + 52) + '" y="' + (y + (n ? 30 : h / 2 + 7)) + '">' + esc(cutText(g.m.name, 14)) + '</text>' +
      g.lines.map((l, i) => '<text class="ts' + (l.warn ? ' warn' : '') + '" x="' + (x + 16) + '" y="' + (y + 54 + lp(ph) * i) + '">' + esc(l.text) + '</text>').join('')); };
  const finish = (pipes, nodes, W, H) => { return '<svg class="ov-draw" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(uiText("Heating now")) + '">' + pipeLayers(pipes) + nodes + '</svg>'; };
  const wide = () => {
    const P = 66, ch = 58, gap = P - ch, hc = ch / 2;
    // the rows: T is the top; everything the pipes need is read from this one layout
    const lay = T => { let yy = T; groups.forEach(g => { const n = nodeH(g), rb = g.rs.length * P - gap, gh = Math.max(n, rb); g.nTop = yy + (gh - n) / 2; g.rTop = yy + (gh - rb) / 2; g.c = yy + gh / 2; yy += gh + gap; });
      const floorEnd = groups.length ? yy - gap : 0, ft = [], labs = []; let end = floorEnd;
      flat.forEach((r, i) => { if (i === 0 || i === ff.length) { const first = i === 0 && !groups.length, lab = first ? T - 10 : end + 22; if (!(i === 0 && i < ff.length && groups.length)) labs.push([headings[i < ff.length ? 0 : 1], lab]); ft.push(first ? T : lab + 8); } else ft.push(ft[i - 1] + P); end = ft[i] + ch; });
      const fc = (g, i) => g.rTop + P * i + hc, rc = i => ft[i] + hc, centres = groups.flatMap(g => g.rs.map((r, i) => fc(g, i))).concat(flat.map((r, i) => rc(i)));
      return {t: T, ft, labs, end, fc, rc, ym: flat.length ? (rc(0) + rc(flat.length - 1)) / 2 : 0, mid: (Math.min(...centres) + Math.max(...centres)) / 2}; };
    // the water leaves the boiler straight when it goes to one place, else beside the middle of the rooms; the boiler never leaves the top of the drawing
    const goes = groups.length + (flat.length ? 1 : 0), supplyY = L => goes === 1 ? (groups.length ? groups[0].c : L.ym) : L.mid - 24;
    let L = lay(24), sY = supplyY(L); if (sY - 42 < 12) { L = lay(24 + 12 - (sY - 42)); sY = supplyY(L); }
    const {t: T0, ft, labs, end, fc, rc, ym} = L, by = sY - 42, yb = Math.max(by + 170, end + 16), bottom = yb + 12;
    // supply: boiler, trunk, a branch to each manifold and to the loose rooms, a rail to the rooms; every piece once
    const wp = [], taps = groups.map(g => ({y: g.c, x: 470, lit: g.rs.some(lit)})).concat(flat.length ? [{y: ym, x: 730, lit: flat.some(lit)}] : []);
    if (goes === 1) wp.push(['M230 ' + sY + 'H' + taps[0].x, any]); else { wp.push(['M230 ' + sY + 'H380', any]); rail(380, sY, taps).forEach(q => wp.push(q)); taps.forEach(t => wp.push(['M380 ' + t.y + 'H' + t.x, t.lit])); }
    groups.forEach(g => { wp.push(['M680 ' + g.c + 'H735', g.rs.some(lit)]); rail(735, g.c, g.rs.map((r, i) => ({y: fc(g, i), lit: lit(r)}))).forEach(q => wp.push(q)); g.rs.forEach((r, i) => wp.push(['M735 ' + fc(g, i) + 'H790', lit(r)])); });
    if (flat.length) { rail(730, ym, flat.map((r, i) => ({y: rc(i), lit: lit(r)}))).forEach(q => wp.push(q)); flat.forEach((r, i) => wp.push(['M730 ' + rc(i) + 'H790', lit(r)])); }
    // return: every room gives its water back on its right side, one rail on the right of the rooms, under the rooms, up into the boiler
    const rets = groups.flatMap(g => g.rs.map((r, i) => ({y: fc(g, i), lit: lit(r)}))).concat(flat.map((r, i) => ({y: rc(i), lit: lit(r)}))), low = Math.max(...rets.map(q => q.y));
    rail(1100, low, rets, 'ret').forEach(q => wp.push(q)); rets.forEach(q => wp.push(['M1070 ' + q.y + 'H1100', q.lit, 'ret'])); wp.push(['M1100 ' + low + 'V' + yb + 'H130V' + (by + 132), any, 'ret']);
    const wn = (flow !== null ? pillText(246, sY - 39, 128 + (boiler.flowOwn ? 20 : 0), fill(uiText("supply {t} °C"), {t: water(flow, boiler.flowOwn)}) + mark(boiler.flowOwn), 26) : '') + (back !== null ? pillText(146, yb - 34, 118 + (boiler.backOwn ? 20 : 0), fill(uiText("return {t} °C"), {t: water(back, boiler.backOwn)}) + mark(boiler.backOwn), 26) : '') + boilerNode(30, by, 200, 132) + groups.map(g => manifoldNode(g, 470, g.nTop, 210)).join('') +
      (fl.length ? '<text class="tl" x="790" y="' + (T0 - 10) + '">' + esc(headings[0]) + '</text>' : '') + labs.map(l => '<text class="tl" x="790" y="' + l[1] + '">' + esc(l[0]) + '</text>').join('') +
      groups.map(g => g.rs.map((r, i) => roomNode(r, 790, g.rTop + P * i, 280, ch)).join('')).join('') + flat.map((r, i) => roomNode(r, 790, ft[i], 280, ch)).join('');
    return finish(wp, wn, 1130, bottom);
  };
  // phone: the water's labels stand beside their pipes (the trunk is lower, so they have room); a second manifold is reached by a rail on the left
  const phone = () => {
    const Q = 58, qh = 54, tr = 144, single = groups.length === 1; let py = tr + 20;
    groups.forEach(g => { g.pTop = py; g.pRooms = py + nodeH(g, 1) + (single ? 28 : 16); py = g.pRooms + Q * (g.rs.length - 1) + qh + 16; });
    const lastEnd = groups.length ? py - 16 : 0, fq = [], plabs = []; let pend = lastEnd;
    flat.forEach((r, i) => { if (i === 0 || i === ff.length) { const lab = i === 0 && !groups.length ? tr + 18 : pend + 26; if (!(i === 0 && i < ff.length && groups.length)) plabs.push([headings[i < ff.length ? 0 : 1], lab]); fq.push(i === 0 && !groups.length ? tr + 32 : lab + 4); } else fq.push(fq[i - 1] + Q); pend = fq[i] + qh; });
    const rqc = i => fq[i] + qh / 2;
    const pp = [['M130 84V' + tr, any]], side = [], xs = groups.length ? 10 : 44;
    // supply: the manifolds (the first from the top, the next from a rail on the left), then the loose rooms on the same left rail; the rooms of a manifold hang on its own rail
    groups.forEach((g, k) => {
      const gy = g.pTop + nodeH(g, 1) / 2, ly = g.rs.some(lit); if (k) side.push({y: gy, x: 20, lit: ly}); else pp.push(['M130 ' + tr + 'V' + g.pTop, ly]);
      rail(44, g.pTop + nodeH(g, 1), g.rs.map((r, i) => ({y: g.pRooms + Q * i + qh / 2, lit: lit(r)}))).forEach(q => pp.push(q)); g.rs.forEach((r, i) => pp.push(['M44 ' + (g.pRooms + Q * i + qh / 2) + 'H56', lit(r)]));
    });
    flat.forEach((r, i) => side.push({y: rqc(i), x: 56, lit: lit(r)}));
    if (side.length) { pp.push(['M130 ' + tr + 'H' + xs, side.some(q => q.lit)]); rail(xs, tr, side).forEach(q => pp.push(q)); side.forEach(q => pp.push(['M' + xs + ' ' + q.y + 'H' + q.x, q.lit])); }
    // return: every room gives its water back on its right side, one rail on the right of the rooms, up to the trunk and into the boiler
    const rets = groups.flatMap(g => g.rs.map((r, i) => ({y: g.pRooms + Q * i + qh / 2, lit: lit(r)}))).concat(flat.map((r, i) => ({y: rqc(i), lit: lit(r)})));
    rail(340, tr, rets, 'ret').forEach(q => pp.push(q)); rets.forEach(q => pp.push(['M326 ' + q.y + 'H340', q.lit, 'ret'])); pp.push(['M340 ' + tr + 'H304V84', any, 'ret']);
    const pH = (flat.length ? pend : lastEnd) + 8;
    const pn = (flow !== null ? pillText(142, 90, 136 + (boiler.flowOwn ? 20 : 0), fill(uiText("supply {t} °C"), {t: water(flow, boiler.flowOwn)}) + mark(boiler.flowOwn), 24) : '') + (back !== null ? pillText(boiler.backOwn ? 140 : 160, 116, 136 + (boiler.backOwn ? 20 : 0), fill(uiText("return {t} °C"), {t: water(back, boiler.backOwn)}) + mark(boiler.backOwn), 24) : '') + boilerNode(50, 6, 260, 78, 1) + groups.map(g => manifoldNode(g, 20, g.pTop, 226, 1)).join('') +
      (single ? '<text class="tl" x="56" y="' + (groups[0].pRooms - 10) + '">' + esc(headings[0]) + '</text>' : '') + plabs.map(l => '<text class="tl" x="56" y="' + l[1] + '">' + esc(l[0]) + '</text>').join('') +
      groups.map(g => g.rs.map((r, i) => roomNode(r, 56, g.pRooms + Q * i, 270, qh, 1)).join('')).join('') + flat.map((r, i) => roomNode(r, 56, fq[i], 270, qh, 1)).join('');
    return finish(pp, pn, 360, pH);
  };
  return '<div class="ov-hh"><h2>' + esc(uiText("Heating now")) + '</h2></div>' +
    (view === 'both' ? '<div class="ov-pw">' + wide() + '</div><div class="ov-pp">' + phone() + '</div>' : '<div class="ov-one">' + (view === 'wide' ? wide() : phone()) + '</div>') +
    '<p class="mut ov-hn">' + esc(uiText("A line is lit when a room asks for heat and the boiler burns for heating.")) + '</p>';
}

const api = {draw: draw, css: CSS};
root.WarmthDrawing = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
// END GENERATED WARMTH DRAWING
// BEGIN GENERATED WARMTH WORDS: scripts/generate_warmth_card.py from data/html/ui-messages*.js (never edit by hand; --check fails on drift)
const DUTCH = {
  "A line is lit when a room asks for heat and the boiler burns for heating.": "Een lijn licht op als een ruimte warmte vraagt en de ketel brandt voor verwarming.",
  "Away": "Afwezig",
  "Back soon": "Straks thuis",
  "Boiler": "Ketel",
  "Boiler pauses": "Ketel rust",
  "Boost": "Boost",
  "Burning": "Brandt",
  "Burning for hot water": "Brandt voor warm water",
  "Door open": "Deur open",
  "FLOOR HEATING": "VLOERVERWARMING",
  "Heat along": "Meeverwarmen",
  "Heating": "Verwarmen",
  "Heating now": "Warmte nu",
  "Heats along": "Verwarmt mee",
  "Holiday": "Vakantie",
  "Hot water": "Warm water",
  "Manifold": "Verdeler",
  "Manifold {n}": "Verdeler {n}",
  "No measurement": "Geen meting",
  "No reading": "Geen meting",
  "Nobody home": "Niemand thuis",
  "Not burning": "Brandt niet",
  "Off": "Uit",
  "Pausing soon": "Pauzeert zo",
  "Plug not reachable": "Plug niet bereikbaar",
  "RADIATORS": "RADIATOREN",
  "Requesting heat": "Vraagt warmte",
  "Smart warm-up": "Slim opwarmen",
  "Summer mode": "Zomerstand",
  "Temporary": "Tijdelijk",
  "Too cold": "Te koud",
  "Valve not reporting": "Kraan meldt zich niet",
  "Warm enough": "Warm genoeg",
  "Warming up": "Warmt op",
  "Window open": "Raam open",
  "Window or door open": "Raam of deur open",
  "burning at {n} %": "brandt op {n} %",
  "pump off": "pomp uit",
  "pump on": "pomp aan",
  "pump {t}": "pomp {t}",
  "return {t} °C": "retour {t} °C",
  "supply {t} °C": "aanvoer {t} °C",
  "target {t}°": "gewenst {t}°",
  "valve open {t}": "kraan open {t}",
  "water {t}": "water {t}"
};
// END GENERATED WARMTH WORDS

const DRAWING = window.WarmthDrawing;
const PHONE_MAX = 640;  // the Hub's breakpoint: a card this wide or less draws the phone drawing
const DASH = '–';
// What this card says that is not the Hub's (English, Dutch). "The Hub is not reporting." is the integration's own sentence.
const OWN = {en: {no_boiler: 'No boiler data.', waiting: 'The Hub is not reporting.', own_sensor: '* your own sensor', would_warm: 'Would warm up', along_warm: 'Warm enough, not heating along.',
  swapped: 'Supply and return seem to be swapped.', swapped_screen: 'Supply and return', flow: 'Water to heating', back: 'Water back',
  not_counting: '{name}: from the boiler. Your own sensor does not count now.',
  nothing: '{name}: your own sensor does not count now. Your boiler gives no temperature here.'},
 nl: {no_boiler: 'Geen ketelgegevens.', waiting: 'De Hub meldt zich niet.', own_sensor: '* je eigen sensor', would_warm: 'Zou opwarmen', along_warm: 'Warm genoeg, verwarmt niet mee.',
  swapped: 'Aanvoer en retour lijken omgewisseld.', swapped_screen: 'Aanvoer en retour', flow: 'Water naar verwarming', back: 'Water terug',
  not_counting: '{name}: van de ketel. Je eigen sensor telt nu niet mee.',
  nothing: '{name}: je eigen sensor telt nu niet mee. Je ketel geeft hier geen temperatuur.'}};
const WAITING_KEY = 'component.emthera.entity.sensor.heat_request.state_attributes.card.state.waiting';
// The boiler activity (heating_link.BOILER_ACTIVITIES): what burns for hot water.
const HOT = new Set(['tapping', 'hot_water', 'keep_warm', 'charging']);
// A room that is off or paused does not ask for heat (the Hub: demand only when the room is not off).
const NO_DEMAND = new Set(['off']);
// The plug's faults that make the Hub say "Plug not reachable" (e32_shelly.FAULTS).
const PLUG_FAULTS = new Set(['unreachable', 'wrong_device', 'auth_failed', 'device_error']);
const VALVE_FAULTS = new Set(['silent', 'offline', 'unpaired', 'missing', 'gateway']);   // the valve's health (the Hub's valves[].health) that is not "ok" and not "waiting"
const STYLE = `:host{display:block;--ot-text:var(--primary-text-color);--ot-muted:var(--secondary-text-color);--ot-faint:var(--disabled-text-color,#a1a5ad);
--ot-surface:var(--card-background-color);--ot-border:var(--divider-color);--ot-field:var(--secondary-text-color);--ot-ov-glow:#d98a00;
--d-heat:var(--state-climate-heat-color,#f5622e);--d-info:var(--info-color,#006fff);--d-ok:var(--success-color,#39a85a);--d-warn:color-mix(in srgb,var(--warning-color,#f0a020) 60%,#000);
--ot-fs-note:15px;color:var(--primary-text-color);font-family:var(--paper-font-body1_-_font-family,Roboto,'Segoe UI',Arial,sans-serif)}
:host([data-theme="dark"]){--ot-ov-glow:#f6b83c;--d-warn:var(--warning-color,#f2ae3d)}
:host([data-view="phone"]){--ot-fs-note:16px}
ha-card{display:block;box-sizing:border-box;padding:16px 16px 12px;border-radius:12px;background:var(--ot-surface);color:var(--ot-text)}
:host([data-view="phone"]) ha-card{padding:16px 8px 8px}
.ov-draw{max-width:1320px;margin:0 auto}
.has-missing .ov-hn.ov-keep{display:block}
.water-link{display:inline-flex;align-items:center;min-height:44px;margin-left:6px;color:var(--primary-color,#03a9f4)}
.missing{margin:0;padding:0 6px 8px;font-size:var(--ot-fs-note);color:var(--ot-muted)}
.ov-node:focus-visible rect.nb{stroke:var(--primary-color,#03a9f4);stroke-width:2.5}
${DRAWING ? DRAWING.css : ''}`;

const locale = hass => hass?.locale?.language || hass?.language || 'en';
const lang = hass => /^nl\b/.test(locale(hass)) ? 'nl' : 'en';
const darkOf = hass => {
 if (typeof hass?.themes?.darkMode === 'boolean') return hass.themes.darkMode;
 try { return window.matchMedia('(prefers-color-scheme: dark)').matches; } catch (e) { return false; }
};
const known = st => !!st && typeof st.state === 'string' && !['unknown', 'unavailable', ''].includes(st.state);
const entityId = value => typeof value === 'string' && value.includes('.') ? value : '';
const safeHref = value => typeof value === 'string' && /^[\w\-./#%?=&]*$/.test(value) && value ? value : '#';
const fill = (text, values = {}) => text.replace(/\{(\w+)\}/g, (all, k) => k in values ? values[k] : all);

class OpenThermostatWarmth extends HTMLElement {
 constructor() {
  super(); this.attachShadow({mode: 'open'}); this._key = null; this._view = null; this._resize = null; this._model = null;
  this.shadowRoot.addEventListener('click', e => this.tapped(e));
 }
 setConfig(config) {
  const rooms = Array.isArray(config?.rooms) ? config.rooms.filter(r => r && typeof r.id === 'string' && entityId(r.reason)) : [];
  if (!rooms.length) throw new Error('This card needs the rooms of Emthera (rooms: [{id, name, reason: sensor.…}]); the Emthera dashboard adds them for you.');
  const b = config.boiler && typeof config.boiler === 'object' ? config.boiler : {};
  this._config = {
   link: config.link === 'OpenTherm' ? 'OpenTherm' : 'EMS',
   boiler: {activity: entityId(b.activity), heating: entityId(b.heating), flow: entityId(b.flow), back: entityId(b.back), power: entityId(b.power)},
   links: {boiler: safeHref(config.links?.boiler), manifold: safeHref(config.links?.manifold), water: safeHref(config.links?.water)},
   manifolds: (Array.isArray(config.manifolds) ? config.manifolds : []).filter(m => m && Array.isArray(m.rooms)).slice(0, 2).map(m => ({
    name: typeof m.name === 'string' ? m.name.trim().slice(0, 40) : '', rooms: m.rooms.filter(id => typeof id === 'string'),
    has_probe: m.has_probe === true, probe: entityId(m.probe), valve: entityId(m.valve), has_pump: m.has_pump === true, pump: entityId(m.pump), problem: entityId(m.problem)})),
   rooms: rooms.map(r => ({id: r.id, name: typeof r.name === 'string' ? r.name : r.id, reason: entityId(r.reason), temperature: entityId(r.temperature),
    setpoint: entityId(r.setpoint), demand: entityId(r.demand), floor: r.floor === true}))};
  this._key = null;
  if (this._hass) this.render();
 }
 set hass(hass) {
  this._hass = hass;
  if (!this._config) return;
  // Only a new state of its own entities, the language, the theme or the width redraws.
  const key = [...this.entities().map(id => hass?.states?.[id]), locale(hass), darkOf(hass), this._view];
  if (this._key && key.length === this._key.length && key.every((v, i) => v === this._key[i])) return;
  this._key = key; this.render();
 }
 connectedCallback() {
  if (!this._resize && typeof ResizeObserver === 'function') this._resize = new ResizeObserver(() => this.measure());
  this._resize?.observe(this);
  this.measure();
 }
 disconnectedCallback() { this._resize?.disconnect(); }
 getCardSize() { return 6; }
 getGridOptions() { return {columns: 12, min_columns: 12}; }
 entities() {
  const c = this._config, b = c.boiler;
  return [b.activity, b.heating, b.flow, b.back, b.power, ...c.rooms.flatMap(r => [r.reason, r.temperature, r.setpoint, r.demand]),
   ...c.manifolds.flatMap(m => [m.probe, m.pump, m.problem])].filter(Boolean);
 }
 st(id) { return id ? this._hass?.states?.[id] || null : null; }
 w(key, values = {}) { return fill(lang(this._hass) === 'nl' && DUTCH[key] ? DUTCH[key] : key, values); }
 // The view by the width of the card (not of the window): the phone drawing up to the Hub's breakpoint.
 measure() {
  const width = this.getBoundingClientRect().width, view = width > 0 && width <= PHONE_MAX ? 'phone' : 'wide';
  if (view === this._view) return;
  this._view = view;
  if (this._hass && this._config) this.render();
 }
 // A figure in °C (a Fahrenheit sensor is converted: the drawing says °C), or null: no state, no number.
 degrees(id) {
  const st = this.st(id);
  if (!known(st) || String(st.state).trim() === '') return null;
  const value = Number(st.state);
  if (!Number.isFinite(value)) return null;
  const unit = st.attributes?.unit_of_measurement;
  return unit === '°F' ? (value - 32) * 5 / 9 : value;
 }
 percent(id) {
  const st = this.st(id);
  const value = known(st) && String(st.state).trim() !== '' ? Number(st.state) : NaN;
  return Number.isFinite(value) ? value : null;
 }
 one(value) { return value.toLocaleString(locale(this._hass), {minimumFractionDigits: 1, maximumFractionDigits: 1, useGrouping: false}); }
 // What the boiler does: the activity, else the boiler's own heating bit (null: not known).
 boiler() {
  const b = this._config.boiler, activity = this.st(b.activity), bit = this.st(b.heating), has = known(activity), flow = this.degrees(b.flow);
  const heating = has ? activity.state === 'heating' : known(bit) ? bit.state === 'on' : false;
  const hot = has && HOT.has(activity.state);
  const power = this.percent(b.power), back = this.degrees(b.back);
  // S7 (1.4.14): what it does is said only when something says it, as the Hub's pages (overview.js boilerNow). A silent boiler sends
  // every value empty; a reading of the owner's own sensor is no sign of the boiler.
  // 1.4.14: a number of the owner's own sensor gets the drawing's mark (own_water.attributes, as the Hub's overview.js).
  const own = id => this.st(id)?.attributes?.source === 'own_sensor';
  const burns = has || known(bit) || power !== null;
  const heard = burns || flow !== null && !own(b.flow) || back !== null && !own(b.back);
  return {known: burns, burning: has ? activity.state !== 'idle' : known(bit) ? heating : power > 0, heating, hot, power, flow, back, heard,
   flowOwn: flow !== null && own(b.flow), backOwn: back !== null && own(b.back)};
 }
 // The room's short state, in the words of the Hub's drawing (overview.js shortSay).
 short(st) {
  if (!known(st)) return '';
  const key = st.state.replace(/^(warm_up|away_return)_watching$/, '$1'), opening = st.attributes?.opening;
  // 1.4.14 (A-HA): a Hub that only watches along (the sensor's attribute) says the words of the Hub's drawing (overview.js shortSay): nothing of heat.
  const watchSay = {wants_heat: () => this.w("Too cold"), follow: () => this.w("Heat along"), warm_up: () => OWN[lang(this._hass)].would_warm, away_return: () => this.w("Back soon")};
  if ((st.attributes?.watching === true || st.attributes?.no_ask === true || st.state.endsWith('_watching')) && Object.hasOwn(watchSay, key)) return watchSay[key]();
  if (key === 'window_open') return opening === 'door' ? this.w("Door open") : opening === 'window' ? this.w("Window open") : this.w("Window or door open");
  const map = {follow: () => this.w(st.attributes?.values?.says ? "Heat along" : "Heats along"), off: () => this.w("Off"), summer: () => this.w("Summer mode"), window_pending: () => this.w("Pausing soon"),
   no_measurement: () => this.w("No reading"), hot_water: () => this.w("Hot water"), boiler_pause: () => this.w("Boiler pauses"),
   warm_up: () => this.w("Warming up"), away_return: () => this.w("Warming up"), holiday: () => this.w("Holiday"), away: () => this.w("Away"),
   room_away: () => this.w("Nobody home"), house_away: () => this.w("Nobody home"), boost: () => this.w("Boost"),
   temporary: () => this.w("Temporary"), heating: () => this.w("Heating"),
   wants_heat: () => this.w("Requesting heat"), warm_enough: () => this.w("Warm enough")};
  return Object.hasOwn(map, key) ? map[key]() : '';  // a reason this card does not know: no raw key on the screen
 }
 room(r) {
  const reason = this.st(r.reason), key = known(reason) ? reason.state : '';
  let temp = this.degrees(r.temperature);
  if (temp === null && known(reason) && typeof reason.attributes?.temperature === 'number') temp = reason.attributes.temperature;
  let goal = this.degrees(r.setpoint);
  if (goal === null && known(reason) && typeof reason.attributes?.setpoint === 'number') goal = reason.attributes.setpoint;
  if (key === 'off') goal = null;
  // Heat along only and warmer than it heats along to (P15, as the room card). The box fits two words; the whole sentence is its label.
  const a = reason?.attributes, warm = key === 'follow' && a?.watching !== true && a?.no_ask !== true && a?.line !== 'follow_watching' && !a?.values?.says && temp !== null && goal !== null && temp > goal;
  const say = warm ? this.w("Warm enough") : this.short(reason);
  return {id: r.id, name: r.name, say: say, full: warm ? OWN[lang(this._hass)].along_warm : say, temp: temp, goal: goal !== null ? this.w("target {t}°", {t: this.one(goal)}) : '',
   demand: known(reason) && !NO_DEMAND.has(key) && this.st(r.demand)?.state === 'on', floor: r.floor};
 }
 // What the Hub says of the parts chosen on a manifold (overview.js manifoldLines).
 lines(m) {
  const lines = [];
  if (m.has_probe) {
   const st = this.st(m.probe), value = this.degrees(m.probe), reading = st?.attributes?.reading;
   const dash = {text: this.w("water {t}", {t: DASH}), warn: false};
   lines.push(value === null || reading === 'waiting' ? dash : reading === undefined || reading === 'ok'
    ? {text: this.w("water {t}", {t: this.one(value) + ' °C'}), warn: false} : {text: this.w("No measurement"), warn: true});
  }
  if (m.valve) {
   const valve = this.st(m.valve), health = valve?.attributes?.reading, open = this.percent(m.valve);
   if (valve && valve.state !== 'unavailable' && VALVE_FAULTS.has(health)) lines.push({text: this.w("Valve not reporting"), warn: true});
   else if (open !== null && open >= 0 && open <= 100 && (health === undefined || health === 'ok')) lines.push({text: this.w("valve open {t}", {t: Math.round(open) + ' %'}), warn: false});
  }
  if (m.has_pump) {
   const pump = this.st(m.pump), fault = this.st(m.problem);
   lines.push(known(fault) && PLUG_FAULTS.has(fault.state) ? {text: this.w("Plug not reachable"), warn: true}
    : known(pump) && pump.state === 'on' ? {text: this.w("pump on"), warn: false}
    : known(pump) && pump.state === 'off' ? {text: this.w("pump off"), warn: false} : {text: this.w("pump {t}", {t: DASH}), warn: false});
  }
  return lines;
 }
 model() {
  const c = this._config, boiler = this.boiler();
  const manifolds = c.manifolds.map((m, i) => ({name: m.name || (i === 0 ? this.w("Manifold") : this.w("Manifold {n}", {n: i + 1})), rooms: m.rooms, lines: this.lines(m)}));
  // While the Hub asks the boiler nothing (the reason sensors' attribute) no room is lit, as on the Hub; the boiler and the pump
  // still say what the devices report.
  const quiet = this.quiet();
  return {view: this._view || 'wide', link: c.link, boiler, manifolds, rooms: c.rooms.map(r => this.room(r)).map(r => quiet ? {...r, demand: false} : r),
   links: {boiler: [c.links.boiler, ''], manifold: [c.links.manifold, ''], room: id => ['#room/' + encodeURIComponent(id), '']}};
 }
 quiet() { return this._config.rooms.some(r => { const a = this.st(r.reason)?.attributes; return a?.watching === true || a?.no_ask === true; }); }
 // The Hub's drawing; while it asks nothing without the sentence about lines that light up (overview.js).
 drawn(model) {
  const html = DRAWING.draw(model, {t: key => this.w(key), locale: locale(this._hass)});
  const shown = this.quiet() ? html.replace(/<p class="mut ov-hn">[^<]*<\/p>$/, '') : html;
  return shown + (model.boiler.flowOwn || model.boiler.backOwn ? '<p class="mut ov-hn ov-keep">' + OWN[lang(this._hass)].own_sensor + '</p>' : '')
   + this.waterLines();
 }
 // 1.4.14, under the drawing (ov-keep: also while no boiler data is said): supply and return swapped (the pipes' own attribute, own_water.py) with the way to that screen; and a
 // chosen sensor of your own that does not count now, in the Boiler tab's words.
 waterLines() {
  const own = OWN[lang(this._hass)], {flow, back} = this._config.boiler, href = this._config.links.water;
  const line = (kind, inner) => '<p class="mut ov-hn ov-keep" data-water-line="' + kind + '">' + inner + '</p>';
  let out = [flow, back].some(id => this.st(id)?.attributes?.swapped === true)
   ? line('swapped', own.swapped + (href !== '#' ? ' <a class="water-link" data-water href="' + href + '">' + own.swapped_screen + '</a>' : '')) : '';
  for (const [id, name] of [[flow, own.flow], [back, own.back]]) {
   const a = this.st(id)?.attributes;
   if (a?.source === 'boiler' && a.sensor_state) out += line('lost', fill(typeof a.boiler_temperature === 'number' ? own.not_counting : own.nothing, {name}));
  }
  return out;
 }
 // One line of what is missing: the whole Hub, or the boiler. Nothing else is missing that the drawing does not show itself.
 missing(model) {
  const own = OWN[lang(this._hass)];
  const heard = model.boiler.heard || model.rooms.some(r => r.temp !== null || r.say);
  if (!heard) {
   let text = '';
   try { text = this._hass?.localize?.(WAITING_KEY) || ''; } catch (e) { text = ''; }
   return typeof text === 'string' && text ? text : own.waiting;
  }
  return model.boiler.heard ? '' : own.no_boiler;
 }
 render() {
  const hass = this._hass, config = this._config;
  if (!hass || !config || !DRAWING) return;
  if (darkOf(hass)) this.setAttribute('data-theme', 'dark'); else this.removeAttribute('data-theme');
  this.setAttribute('data-view', this._view || 'wide');
  const model = this.model(), words = this.missing(model);
  this._model = model;
  let html = this.drawn(model);
  if (words) {
   const line = '<p class="missing" role="status">' + words.replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch])) + '</p>';
   const head = /^<div class="ov-hh">[\s\S]*?<\/div>/.exec(html);
   html = head ? head[0] + line + html.slice(head[0].length) : html + line;
  }
  const card = document.createElement('ha-card');
  if (words) card.className = 'has-missing';
  card.innerHTML = html;
  const style = document.createElement('style');
  style.textContent = STYLE;
  this.shadowRoot.replaceChildren(style, card);
 }
 // A tap keeps the page where it is: a room opens its Reason sensor (what the room's status card opens), the boiler and the manifold their place.
 tapped(event) {
  const node = event.target?.closest?.('a.ov-node, a[data-water]');
  if (!node) return;
  event.preventDefault();
  const id = node.getAttribute('data-room-node');
  if (id) {
   const room = this._config.rooms.find(r => r.id === id);
   if (room) this.dispatchEvent(new CustomEvent('hass-more-info', {bubbles: true, composed: true, detail: {entityId: room.reason}}));
   return;
  }
  const href = node.getAttribute('href') || '';
  if (href.startsWith('/')) {
   try { history.pushState(null, '', href); window.dispatchEvent(new CustomEvent('location-changed', {detail: {replace: false}})); } catch (e) { /* no history here */ }
  }
 }
}
// The same guard as the other cards: define now, and again whenever the registry in use lacks the element.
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
 const timer = setInterval(check, 500);
 setTimeout(() => clearInterval(timer), 30000);
 document.addEventListener('visibilitychange', check);
 return check;
};
ensureDefined('openthermostat-warmth', OpenThermostatWarmth);
window.customCards = window.customCards || [];
if (!window.customCards.some(c => c.type === 'openthermostat-warmth'))
 window.customCards.push({type: 'openthermostat-warmth', name: 'Emthera heating now', description: 'The boiler, the manifolds and the rooms as the Hub draws them: a line is lit when a room asks for heat and the boiler burns for heating.'});
