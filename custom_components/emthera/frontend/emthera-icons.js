/* Emthera icon set: the Emthera mark as the icon "emthera:mark", and the dashboard's sidebar icon.
 *
 * Loaded first on every Home Assistant page (week_planner.ICON_URL). Two jobs:
 *  1. Register the icon set "emthera" in window.customIcons (Home Assistant's own hook for icon sets of integrations).
 *     Any icon name of the set draws the mark.
 *  2. Swap the sidebar item of this integration's dashboards from the general icon (the one the integration registers,
 *     dashboard.PANEL_ICON) to emthera:mark.
 *
 * Why a swap and not simply registering the panel with emthera:mark: Home Assistant's <ha-icon> asks window.customIcons
 * ONCE, when its icon is set. A set that is not registered by then (the script is late, blocked, failed to load, a
 * different Home Assistant) draws NOTHING (it falls back to <iron-icon>, which no longer exists), and it is never
 * redrawn when the set shows up later. The general icon is drawn by Home Assistant itself in every case, so:
 *  - the swap only starts after this script has registered the set;
 *  - a hidden probe (a copy of our own item's icon element) must first draw the mark: only then the real items are swapped,
 *    so a set that does not draw costs not even one empty frame;
 *  - only an item that still has exactly the general icon is swapped (another icon chosen by somebody is theirs);
 *  - a swapped item stays only while the mark is really drawn (its inner <ha-svg-icon> holds our path); otherwise the
 *    general icon is put back.
 * Everything that can fail ends in the general icon, never in an empty space.
 */
const ICON_SET = 'emthera';
const ICON_NAME = 'mark';
const FALLBACK_ICON = 'mdi:thermostat';
const PANEL_PREFIX = 'open-thermostat-';
const MARK_VIEW_BOX = '4.25 4.25 39.5 39.5';
const MARK_PATH = 'M40.75 24A16.75 16.75 0 1 0 35.844 35.844A2.75 2.75 0 0 0 35.844 31.955A2.75 2.75 0 0 0 31.955 31.955A11.25 11.25 0 0 1 13.091 26.75H38A2.75 2.75 0 0 0 40.75 24ZM13.091 21.25A11.25 11.25 0 0 1 34.909 21.25H13.091Z';
const DOT_PATH = 'M29.299 33.899a4.6 4.6 0 1 0 9.2 0a4.6 4.6 0 1 0 -9.2 0Z';
// 'solid': the dot is drawn in the icon's one colour, in the same path. 'light': the dot is the secondary path, which
// Home Assistant draws at half strength.
const DOT_VARIANT = 'solid';

const MARK_ICON = ICON_SET + ':' + ICON_NAME;
const swapped = new WeakSet();
const givenUp = new WeakSet();

function markIcon() {
  if (DOT_VARIANT === 'light') return { path: MARK_PATH, secondaryPath: DOT_PATH, viewBox: MARK_VIEW_BOX };
  return { path: MARK_PATH + DOT_PATH, viewBox: MARK_VIEW_BOX };
}

function expectedPath() {
  return markIcon().path;
}

/** Register the set. True when the set is ours and works. */
function register() {
  try {
    const sets = (window.customIcons = window.customIcons || {});
    if (sets[ICON_SET] && !sets[ICON_SET].emthera) return false; // somebody else's set under our name: do not touch
    sets[ICON_SET] = { emthera: true, getIcon: () => markIcon() }; // every name draws the mark
    return typeof sets[ICON_SET].getIcon === 'function';
  } catch (error) {
    return false;
  }
}

/** True when the mark is on the screen: the inner svg icon holds our path (not the general icon's, not nothing). */
function drawn(icon) {
  const svg = icon.shadowRoot && icon.shadowRoot.querySelector('ha-svg-icon');
  return !!svg && svg.path === expectedPath();
}

/** Put the general icon back and never try this element again. */
function revert(icon) {
  swapped.delete(icon);
  givenUp.add(icon);
  try {
    if (icon.icon === MARK_ICON) icon.icon = FALLBACK_ICON;
  } catch (error) { /* the element is gone */ }
}

/** Wait (at most about two seconds) until the mark is drawn; otherwise revert. */
function verify(icon, tries) {
  try {
    if (!icon.isConnected) return;
    if (icon.icon !== MARK_ICON) return; // somebody else set another icon: it is theirs now
    if (drawn(icon)) return;
    if (tries >= 20) {
      revert(icon);
      return;
    }
    setTimeout(() => verify(icon, tries + 1), 100);
  } catch (error) {
    revert(icon);
  }
}

let sidebar = null;
let observer = null;
let probeState = 'new'; // new -> testing -> ok | failed
let probeTries = 0;

/** The probe: a hidden copy of one of our items' icon element (same element class and registry) is given the mark; only
 *  when it really draws it, the real items are swapped. After a failure it tries again, at most twice, 10 s apart. */
function probe(icon) {
  if (probeState !== 'new') return;
  probeState = 'testing';
  probeTries++;
  let copy = null;
  const finish = (ok) => {
    try { if (copy && copy.parentNode) copy.parentNode.removeChild(copy); } catch (error) { /* gone */ }
    probeState = ok ? 'ok' : 'failed';
    if (!ok && probeTries < 3) setTimeout(() => { if (probeState === 'failed') probeState = 'new'; }, 10000);
    if (ok) scan();
  };
  try {
    copy = icon.cloneNode(false);
    copy.removeAttribute('slot');
    copy.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden;visibility:hidden';
    icon.parentNode.appendChild(copy);
    copy.icon = MARK_ICON;
    const check = (tries) => {
      try {
        const svg = copy.shadowRoot && copy.shadowRoot.querySelector('ha-svg-icon');
        if (svg && svg.path === expectedPath()) return finish(true);
        if (tries >= 20) return finish(false);
        setTimeout(() => check(tries + 1), 100);
      } catch (error) {
        finish(false);
      }
    };
    check(0);
  } catch (error) {
    finish(false);
  }
}

function swap(icon) {
  if (probeState !== 'ok') {
    probe(icon);
    return;
  }
  if (swapped.has(icon) || givenUp.has(icon)) return;
  if (icon.icon !== FALLBACK_ICON) return; // not ours to change: another icon chosen by somebody
  swapped.add(icon);
  icon.icon = MARK_ICON;
  verify(icon, 0);
}

function findSidebar() {
  const queue = [document.querySelector('home-assistant')];
  let budget = 24;
  while (queue.length && budget-- > 0) {
    const host = queue.shift();
    const root = host && host.shadowRoot;
    if (!root) continue;
    const found = root.querySelector('ha-sidebar');
    if (found) return found;
    for (const child of root.children) queue.push(child);
  }
  return null;
}

function scan() {
  const root = sidebar && sidebar.shadowRoot;
  if (!root) return;
  const items = root.querySelectorAll('[id^="sidebar-panel-' + PANEL_PREFIX + '"] ha-icon');
  for (const icon of items) {
    if (icon.icon === FALLBACK_ICON) swap(icon);
  }
}

function tick() {
  try {
    if (!sidebar || !sidebar.isConnected || !sidebar.shadowRoot) {
      if (observer) observer.disconnect();
      observer = null;
      sidebar = findSidebar();
      if (sidebar && sidebar.shadowRoot) {
        observer = new MutationObserver(scan);
        observer.observe(sidebar.shadowRoot, { childList: true, subtree: true });
      } else {
        sidebar = null;
      }
    }
    scan();
  } catch (error) { /* the general icon stays */ }
  setTimeout(tick, sidebar ? 2000 : 300);
}

if (!window.__emtheraIcons) {
  window.__emtheraIcons = true;
  if (register()) tick();
}
