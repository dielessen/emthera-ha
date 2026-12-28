"""The settings panel's block "Share data with Emthera" (TESTER-AUTO-5, Settings -> Installation, under the list of the Hub's own screens).

The Hub shares the boiler's data by itself after ONE permission (design TESTER-AUTO, section 7b). Home Assistant sends nothing: this module only
reads the Hub's ``GET /share`` and writes the user's permission and pick through ``POST /share/permission`` and ``POST /share/pick``. The panel
asks for the block with ``share_state``; an answer of ``{"share": None}`` (the old gateway, a Hub without the routes, a boiler link without a
collector, a Hub that cannot be reached) means the block is not shown. No entity, no Repairs item, no notification.

The permission text is NOT written here: it comes from ``share_format/consent_auto.json`` (the one source; the Hub serves a byte for byte copy), in
the viewer's language, with the form of the recording paragraph that belongs to the boiler link. The pick's list is the boiler catalogue Home
Assistant ships (the list of types of the Hub's "Kies je ketel"), grouped by brand.

Actions (administrators only, like every action of the panel; ``values`` may carry ``language``):

- ``share_state`` -> ``{"share": None | {"doc", "text", "version", "boilers"[, "readout"][, "old_hub"]}}`` (``old_hub``: the Hub does not know this text, T7); ``{"share": None, "unreadable": True}`` for a Hub that has the
  routes but whose answer cannot be read (the block then says so in one line, as the Hub's own page does); ``readout`` (1.4.11, only when known) is what the Heating page knows of the
  round that reads an OpenTherm boiler out: "running", "auto", "never", "unavailable" or "stopped"
- ``share_permission {on: bool, text_version}`` -> the same; ``on: true`` carries the version of the text the panel showed (``version`` of
  share_state), the Hub refuses another one
- ``share_pick {brand, model} | {other} | {}`` -> the same (``{}`` clears the pick)
- ``share_forget`` -> the same: switches sharing off and asks Emthera to delete what this Hub shared (``POST /share/forget`` with ``{}``; AUTO-4B).
  The document's ``forget`` member says how far the request is: null, or ``{state, asked_at, sent_at, last_try}``.
"""
from __future__ import annotations

import re

# The members of the Hub's document the panel may see (the contract's names, unchanged; `row` names a control-table row and stays on the Hub).
DOC_KEYS = ("supported", "configured", "link", "expired", "permission", "boiler", "state", "seen", "waiting_for", "days_left", "sent_at", "last_try", "reference", "forget", "days_sent", "agreed_text")
OTHER_MAX = 40
PHRASE = re.compile(r"^[A-Za-z0-9 \-/.]{1,40}$")  # what the Hub accepts for a brand, a model or a free text


def sendable(text):
    """The words as the panel's list (and the Hub's own pages) send them: a few Buderus names carry an asterisk, which the Hub does not accept; it goes as a space."""
    return re.sub(r" +", " ", re.sub(r"[^A-Za-z0-9 \-/.]", " ", str(text))).strip()[:40].strip()


def pick_words(type_id):
    """{brand, model} - exactly the words the pick list sends for a selectable type (_boilers) - or None for a type that is not in the list (D5, D7).
    The Hub names its list id from these words alone (src/tester/SharePickList.h, pickListId): test_settings_share_choice.py proves that for every type."""
    from .boiler_choice import models
    item = models().get(type_id) if type(type_id) is str else None
    if type(item) is not dict or item.get("selectable", True) is False:
        return None
    brand, name = item.get("brand"), item.get("name")
    if type(brand) is not str or type(name) is not str or not brand or not name:
        return None
    words = {"brand": sendable(brand), "model": sendable(name[len(brand) + 1:] if name.startswith(brand + " ") else name)}
    return words if all(PHRASE.fullmatch(v) for v in words.values()) else None


def _choice(hass, entry):
    """What the Hub says of the boiler choice (1.4.12, boiler_choice.py): ``None`` for a Hub that does not say it (1.4.10, 1.4.11: the block stays as it was),
    else the line "Your boiler" ({name, other, type}), the connection and the words of the pick (None: nothing is sent). Nothing is kept here."""
    from .v1_boiler_fields import boiler_cache
    cache = boiler_cache(hass, getattr(entry, "entry_id", None))
    if cache is None or not getattr(cache, "choice", None) or not cache.choice.active:
        return None
    shown = cache.shown()
    found = {"link": cache.link, "name": shown["name"], "other": shown["other"], "type": shown["type"], "words": pick_words(shown["type"]) if shown["type"] else None}
    why = _no_name(cache.choice.type(), found)
    return {**found, "no_name": why} if why else found


def _no_name(saved, choice):
    """AA7: why the name of the type the Hub keeps does not go along: "unread" (an id this list does not know), "old" (a type that can no longer be chosen) or
    "twin" (an old one called exactly like a type of the list, C4: the Hub's own page says nothing then). None: it goes, or no type was saved."""
    if not saved or choice["words"] is not None:
        return None
    if choice["type"] is None:
        return "unread"
    from .boiler_choice import models
    mine = models()[choice["type"]]
    return "twin" if any(item.get("selectable", True) is not False and (item.get("brand"), item.get("name")) == (mine.get("brand"), mine.get("name"))
                         for item in models().values() if type(item) is dict and item is not mine) else "old"


def _boilers():
    """[{brand, types}] of the boiler catalogue Home Assistant ships (the selectable models), as the Hub's pick lists them."""
    from .boiler_choice import models
    brands: dict[str, set[str]] = {}
    for item in models().values():
        if type(item) is not dict or item.get("selectable", True) is False:
            continue
        brand, name = item.get("brand"), item.get("name")
        if type(brand) is not str or type(name) is not str or not brand or not name:
            continue
        brands.setdefault(brand, set()).add(name[len(brand) + 1:] if name.startswith(brand + " ") else name)
    return [{"brand": b, "types": sorted(brands[b], key=str.casefold)} for b in sorted(brands, key=str.casefold)]


def _text(lang, link="ems"):
    from .share_format import consent
    return consent.text_auto(consent.load_auto(), lang, link)


def _version():
    from .share_format import consent
    return consent.version(consent.load_auto())


def _clean(doc):
    """The contract's document cut to the members the panel reads; None for anything that is not a document of a Hub that shares."""
    if type(doc) is not dict or doc.get("supported") is not True:
        return None
    if type(doc.get("permission")) is not dict or type(doc.get("boiler")) is not dict:
        return None
    return {key: doc[key] for key in DOC_KEYS if key in doc}


def readout_of(scan):
    """What the Hub's own page makes of the readout round (data/html/boiler-share.js, load): "running" while it runs, "auto" when it has run (a finished round
    the Hub has not counted yet) or has not run and starts by itself, "never" when it has not run and does not start by itself, "unavailable" (no memory to keep
    it), "stopped"; None when the answer says nothing the page would trust."""
    if type(scan) is not dict:
        return None
    state = scan.get("state")
    if state in ("running", "unavailable", "stopped"):
        return state
    if state == "done":
        return "auto"
    if state == "never":
        return "never" if scan.get("auto_done") is True else "auto"
    return None


async def _readout(hass, entry, clean):
    """The readout round of an OpenTherm Hub that waits for it: one more read of a route the integration reads already (ot_scan); a failure says nothing."""
    if clean.get("link") != "opentherm" or "scan" not in (clean.get("waiting_for") if type(clean.get("waiting_for")) is list else []):
        return None
    from .controller_link import OT_SCAN
    try:
        return readout_of(await _call(hass, entry, lambda c: c.async_tester_read(OT_SCAN), False))
    except Exception:  # noqa: BLE001  # a side read: whatever goes wrong with it, the block is drawn without a statement about the round
        return None


async def _view(hass, entry, doc, values):
    clean = _clean(doc)
    if clean is None:
        return None
    lang = language(hass, values.get("language") if isinstance(values, dict) else None)
    # the form of the text of the Hub's own link (EISEN-MEEKIJKEN-TESTERS A4, step 2: an OpenTherm Hub sends its round, an EMS Hub a half hour)
    text = await hass.async_add_executor_job(_text, lang, "opentherm" if clean.get("link") == "opentherm" else "ems")
    # the boiler catalogue is a packaged file (ems_devices.products): read once, never in the event loop
    view = {"doc": clean, "text": text, "version": await hass.async_add_executor_job(_version),
            "boilers": await hass.async_add_executor_job(_boilers)}
    if "agreed_text" not in clean:  # T7: a Hub that writes no `agreed_text` does not know this text and refuses its yes (400 text_version)
        view["old_hub"] = True
    choice = await hass.async_add_executor_job(_choice, hass, entry)
    if choice is not None:  # only on a Hub that says the choice: the block then asks for no boiler (D1); the words of the pick stay here
        view["choice"] = {key: choice[key] for key in ("link", "name", "other", "type", "no_name") if key in choice}
    readout = await _readout(hass, entry, clean)
    if readout is not None:  # only where the Hub's own page has one; else the key is not there (the page then promises nothing)
        view["readout"] = readout
    return view


UNREADABLE = object()  # what a read of the Hub gave back when the Hub is there but its answer could not be had


async def _call(hass, entry, call, write):
    """call(client) in one sign-in: the Hub's document, or None when this Hub has nothing to say about sharing."""
    from .controller_link import ControllerLinkError, HeatingPlanRejected
    from .e32_system import async_e32_call, link_for
    link = link_for(hass, entry)
    if link is None:
        return None
    try:
        return await async_e32_call(link, call, write=write)
    except HeatingPlanRejected as err:
        # 409: a link without a collector (not_supported), else the Hub is busy (a boiler test runs; the answer is a text or device_busy)
        key = ("share_no_storage" if (err.status, err.error) == (503, "no_storage") else "share_refused" if err.status != 409 else "share_not_supported" if err.error == "not_supported"
               else "share_permission_off" if err.error == "permission_off" else "share_nothing_sent" if err.error == "nothing_sent"
               else "share_forget_pending" if err.error == "forget_pending" else "share_forget_not_arrived" if err.error == "forget_not_arrived" else "share_busy")
        raise SettingsError(key, error=err.error) from None
    except ControllerLinkError as err:
        if write and str(err) == "controller_no_own_password":
            raise SettingsError("e32_no_own_password") from None
        if write:
            raise SettingsError("share_refused", error="unreachable") from None
        # no such route (the old gateway, an older Hub), a Hub that cannot be reached now or is not signed in: the block is simply not shown (as before); an answer
        # that is not understood is told apart from it (1.4.11), as the Hub's own page does: the block says in one line that it cannot be read
        return UNREADABLE if str(err) == "controller_response_invalid" else None


async def share_state(hass, entry, item, values):
    doc = await _call(hass, entry, lambda c: c.async_share(), False)
    # 1.4.11 (D4a, as the Hub's page): a Hub that supports nothing, has no such route or has no link shows nothing; an answer that is no sharing document,
    # or none at all, is said in one line
    unreadable = doc is UNREADABLE or (doc is not None and not (type(doc) is dict and doc.get("supported") is False) and _clean(doc) is None)
    if unreadable:
        return {"share": None, "unreadable": True}
    return {"share": await _view(hass, entry, doc, values)}


async def share_permission(hass, entry, item, values):
    on = values.get("on") if isinstance(values, dict) else None
    if type(on) is not bool:
        raise SettingsError("setup_invalid", "on")
    from .controller_link import SHARE_PERMISSION
    document = {"on": False}
    if on:
        # Controleur N7: the version of the text the panel SHOWED (it came with share_state), not of the file now; the Hub refuses another version
        shown = values.get("text_version")
        if type(shown) is not int or not 1 <= shown <= 999:
            raise SettingsError("setup_invalid", "text_version")
        document = {"on": True, "text_version": shown}
    doc = await _call(hass, entry, lambda c: c.async_share(SHARE_PERMISSION, document), True)
    if on:
        doc = await _name_with_yes(hass, entry, doc)
    return {"share": await _view(hass, entry, doc, values)}


async def _name_with_yes(hass, entry, doc):
    """D5: after a yes, and only on a Hub that says the choice, the type of the boiler goes along as the pick - exactly the words the pick list sends for that
    type - when it is a type of that list and the Hub keeps another pick. Else nothing: no type, a type that is not in the list, an OpenTherm boiler (never a
    pick, D2), a Hub without the choice (its own list does it). A pick that was there stays. The permission is already given: a Hub that refuses the pick
    leaves the yes standing and the answer of the permission is what the panel gets."""
    clean = _clean(doc)
    if clean is None or clean.get("link") == "opentherm":
        return doc
    choice = await hass.async_add_executor_job(_choice, hass, entry)
    if choice is None or choice["link"] == "opentherm" or choice["words"] is None:
        return doc
    stored = clean["boiler"].get("pick")
    stored = stored if type(stored) is dict else {}
    if not stored.get("other") and stored.get("brand") == choice["words"]["brand"] and stored.get("model") == choice["words"]["model"]:
        return doc
    from .controller_link import SHARE_PICK
    try:
        picked = await _call(hass, entry, lambda c: c.async_share(SHARE_PICK, dict(choice["words"])), True)
    except SettingsError:
        return doc
    return picked if _clean(picked) is not None else doc


async def share_pick(hass, entry, item, values):
    """A pick from the list (brand and model), the boiler that is not in the list (other), or nothing (clears it)."""
    if not isinstance(values, dict):
        raise SettingsError("setup_invalid", "pick")
    brand, model, other = values.get("brand"), values.get("model"), values.get("other")
    if other is not None:
        if type(other) is not str or not PHRASE.fullmatch(other) or brand is not None or model is not None:
            raise SettingsError("setup_invalid", "other")
        document = {"other": other}
    elif brand is not None or model is not None:
        if type(brand) is not str or type(model) is not str or not PHRASE.fullmatch(brand) or not PHRASE.fullmatch(model):
            raise SettingsError("setup_invalid", "model")
        document = {"brand": brand, "model": model}
    else:
        document = {}
    if other is not None:
        # AA8: only an older Hub, which never says its own choice, still has the panel's chooser. Text 7 says that what a person types is not sent, and a Hub that
        # knows that text (it writes `agreed_text`) would send the mark "not in the list" for it.
        now = _clean(await _call(hass, entry, lambda c: c.async_share(), False))
        if now is None or "agreed_text" in now:
            raise SettingsError("setup_invalid", "other")
    from .controller_link import SHARE_PICK
    doc = await _call(hass, entry, lambda c: c.async_share(SHARE_PICK, document), True)
    return {"share": await _view(hass, entry, doc, values)}

async def share_forget(hass, entry, item, values):
    """Sharing off and ONE request to Emthera to delete what this Hub shared; the Hub sends it by itself (tries again later, gives up after 14 days)."""
    from .controller_link import SHARE_FORGET
    doc = await _call(hass, entry, lambda c: c.async_share(SHARE_FORGET, {}), True)
    return {"share": await _view(hass, entry, doc, values)}


ACTIONS = {"share_state": share_state, "share_permission": share_permission, "share_pick": share_pick, "share_forget": share_forget}

# At the end on purpose: settings.py loads Installation, which reads ACTIONS above. Imported first, this module must
# already have them (tests_native/test_settings_load_first.py).
from .settings import SettingsError, language  # noqa: E402
