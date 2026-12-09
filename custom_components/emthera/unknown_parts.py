"""What a Hub sent that this version of the integration does not know (EISEN-WAARDEN-OPENTHERM-1411, Deel 2, H5 and H6).

A newer Hub may write a key, a number, a word or a state this version does not know. The readers (ot_fields.py, boiler_fields.py,
ot_scan.py, heating_link.py) leave such a part out and use the rest of the document; they tell it here. Each part gets ONE warning
in the log per start of Home Assistant, and the diagnostics download counts them. No Repairs item: it is information, nothing the
owner has to do. The line promises nothing (whether a later version reads the part is not known here).

What is kept: short words made of plain characters (a key, a number, a word of the Hub's), never a value, a name or an address.
"""
import logging
import re

_LOGGER = logging.getLogger(__name__)
_PLAIN = re.compile(r"[^A-Za-z0-9_.:/ -]")
MAX_KINDS = 64        # different parts kept apart; more are counted together
_SEEN = {}            # (document, part): how often


def _plain(text, limit=48):
    return _PLAIN.sub("?", str(text))[:limit]


def note(document, part):
    """One part of ``document`` (a topic or the name of the answer) that this version left out or read as "no value"."""
    key = (_plain(document), _plain(part))
    if key not in _SEEN and len(_SEEN) >= MAX_KINDS:
        key = ("", "other")
    count = _SEEN.get(key, 0)
    _SEEN[key] = count + 1
    if count == 0:
        _LOGGER.warning("The Hub sent %s in %s, which this version of the Emthera integration does not know: it is left out and "
                        "the rest is used", key[1], key[0] or "its documents")


def diagnostics():
    """For the diagnostics download: how many parts were left out since Home Assistant started, and which."""
    return {"left_out": sum(_SEEN.values()),
            "parts": [{"document": document, "part": part, "times": count} for (document, part), count in sorted(_SEEN.items())]}


def forget():
    """Tests: start again as after a start of Home Assistant."""
    _SEEN.clear()
