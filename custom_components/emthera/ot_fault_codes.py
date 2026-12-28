"""1.4.14 (C12): the maker's fault codes of the chosen OpenTherm family, for the card under "Status and faults".

The same list as the Hub's page Boiler shows (data/html/ot-boiler.js): the Hub never says what the number of the boiler
means; you read the code on the boiler's display and look it up here, in the maker's words. The data is made from the
Hub's own files (ha/make_ot_fault_codes.py, ot_fault_codes.json); the websocket command hands out one family at a time.
"""
import json
from pathlib import Path

import voluptuous as vol
from homeassistant.components import websocket_api

from .ot_fault_families import FAMILIES

_DATA = Path(__file__).with_name("ot_fault_codes.json")
_CACHE = {}


def family(cache):
    """The number of the chosen OpenTherm family when its profile has fault codes, else None (boiler_choice.py)."""
    choice = getattr(cache, "choice", None)
    doc = choice.doc if choice is not None and choice.active else None
    if not doc or doc.get("link") != "opentherm" or doc.get("kind") != "opentherm" or not doc.get("model"):
        return None
    number = doc.get("number")
    return number if type(number) is int and number in FAMILIES else None


def rows(data, number):
    """[[code, severity 0..5, text]] of one family in one language, [] without one."""
    at = data["f"].get(str(number))
    if at is None:
        return []
    return [[code, int(severity), text] for code, severity, text in
            zip(data["c"][at].split("|"), data["s"][at], data["t"][at].split("\n"))]


def _read():
    return json.loads(_DATA.read_text(encoding="utf-8"))


@websocket_api.websocket_command({vol.Required("type"): "emthera/fault_codes", vol.Required("family"): int,
                                  vol.Optional("language"): str})
@websocket_api.async_response
async def ws_fault_codes(hass, connection, msg):
    if not _CACHE:
        _CACHE.update(await hass.async_add_executor_job(_read))
    language = "nl" if str(msg.get("language", "")).lower().startswith("nl") else "en"
    connection.send_result(msg["id"], {"codes": rows(_CACHE[language], msg["family"])})
