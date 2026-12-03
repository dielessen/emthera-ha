"""The boiler's message history (BOILER-HISTORY-1, repaired in BOILER-HISTORY-2): what the boiler reported that was not
normal operation.

Today the boiler's display code is a live value: Home Assistant's History keeps the raw code, the words (meaning,
advice) are only attributes of each state, and nothing lists "what did my boiler say last week". This module keeps that
list, for every user and every boiler table, from the integration's own display-code entity (and its maintenance
message), so it works the same on the E32 gateway of today and on the Hub.

One judgement: the display-code sensor's
    What a display code IS (a fault, a blocking, a lockout, service or test mode, normal running, waiting or an unknown
    code) is decided once, by the display-code sensor for the boiler model the user chose (display_codes.describe, its
    ``severity`` attribute). The history takes that answer and never judges a code a second time, so it never says more,
    less or something else than the sensor and the Now card. Kept as a message: a fault, a blocking, a lockout, service
    or test mode, and the maintenance message H01..H99. Not kept: normal running and waiting, and a code the list does
    not confirm without a service number (0P behind an adapter, display_codes.unconfirmed).

Unknown codes are kept apart
    What the sensor calls an unknown code (not in the list for this boiler, or not settled by that list's rows without
    a service number) is never a message: it never enters the list of LIMIT, never starts
    an episode and never pushes a message out. It has a short list of its own: one line per code (and service number,
    when the boiler gives one) with how often it showed, when first and last, and how long it stayed the last time (the
    time watched, by the same rule as a message's length); at most UNKNOWN_LIMIT codes, the one seen longest ago goes
    first, and a code that left the list keeps its first time and count for when it comes back (``dropped``). The
    Logbook gets one line the first time a code shows (EVENT_UNKNOWN), never again for that code (the codes that had
    their line are remembered, the last LOGGED_LIMIT of them); that first sighting is on disk before its line. Its
    words do not reassure: such a code is often normal operation, but a code that stays or a cold house is a reason to
    look it up. When the user chooses another boiler whose list knows a code, its unknown line goes (``model``); so
    does a line the sensor no longer calls unknown after an update, at the first reading (``judged``).

One episode, not one line per flicker
    A boiler that fails to ignite goes 6A, ignition cycle, 6A, ignition cycle, 6A for minutes (the real evening in
    test_boiler_history.py: ten changes in 2 minutes 40 seconds, then 6A for two and a half hours). The code coming
    back within WINDOW_SECONDS (5 minutes) of leaving is the same episode: the longest gap in that evening was 20 s,
    the ignition tries come every 30-40 s, so 5 minutes is 15 times the longest gap, and a trouble spell that is gone
    for longer than that and then comes back is a new one. An episode ends when the code has stayed away for the
    window; its end is the moment the code left for good, not the moment the window ran out. A message whose code left
    is no longer "still going" on the card from that moment on.

Only what was watched is stated as fact
    A length is the time the integration saw the message. While Home Assistant is off, or the display code cannot be
    read (the E32 or the Hub silent: unavailable or unknown), nobody watches that source. When the source is read again
    the message that was showing keeps the time it was not seen (``unseen``), its length leaves that time out, and when
    it was BLIND_SECONDS or more it also keeps why (``gap``): "ha" only for a stop of Home Assistant that was recorded
    (its stop event), "device" for a display code that could not be read, "unwatched" for any other time the
    integration did not follow the boiler (unloaded, disabled, a crash or a power cut of the host). The card and the
    Logbook then say so in words. A message whose end fell in such a time (``cut``) ends at the first moment it was seen
    gone; its length is still only the time it was seen, never "at least" the whole night. A store that does not say
    until when it was watched (written before it did) gives an open message "length not known" (``lost``). While its
    source cannot be read the card says that, not "still going".

Where it lives
    The last LIMIT (50) episodes, the unknown codes and the codes that had their Logbook line, in a Home Assistant Store
    (versioned; written 30 s after a change, only when something changed; at once when the entry unloads, so a reload
    neither loses a change nor logs a start twice). A change that only counts an unknown code again asks for a write at
    most once in COUNT_WRITE_SECONDS (it is written at the next stop or unload in any case). What is written also says
    until when each source was watched (``watch``): the moment of the write, or when the source went out of sight; while
    something is open it is written again every WATCH_REFRESH_SECONDS, so after a crash or a power cut the time seen is
    short by ten minutes at most; when Home Assistant stops it is written once more and marked as its stop
    (``stopped``), so the night after it reads as "Home Assistant was off". What the store keeps is the table's
    KEY (the table name, the code, the service number, the class), never the words: the words are made when they are
    shown, in the language of whoever looks, from the same tables as the sensor - so an update that corrects a table
    corrects the old lines too. A store written by a newer version is left as it is on disk: the history then says it
    cannot be read, the log says why once, and nothing else of the integration waits on it.

Shown in two places: the card "Recent boiler messages" on the Boiler tab (frontend/boiler-history-card.js, asks the
websocket command below) and the Logbook (logbook.py): one line at the start and one at the end of each message
(EVENT), one line the first time an unknown code shows (EVENT_UNKNOWN). Information only: no Repair, no notification
(notifications.py is not touched), no entity.
"""
from __future__ import annotations

import logging
import time

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import callback
from homeassistant.exceptions import UnsupportedStorageVersionError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.storage import Store

from .const import DOMAIN
from .display_code_table import GENERIC, MODELS, SEVERITIES, TABLES, UNKNOWN
from .display_codes import describe, language_index, normalise, unconfirmed

_LOGGER = logging.getLogger(__name__)

# The one figure for "the same episode": notifications.FAULT_WINDOW_SECONDS reads it, so the phone follows the Boiler tab.
WINDOW_SECONDS = 300
LIMIT = 50
UNKNOWN_LIMIT = 20
LOGGED_LIMIT = 200
# A time not watched shorter than this (a reload of the integration, a short blink of the E32) is left out of the
# length but gets no sentence: the card shows whole minutes.
BLIND_SECONDS = 60
STORE_VERSION = 1
# The version of the sensor's judgement (display_codes.describe) the unknown list was last judged with: a store of an
# older one (none written) is judged again once at the first reading, also with no boiler model chosen (DISPLAY-JUDGE-1
# round 2, F2). Raise it when describe judges codes differently.
JUDGED = 2
SAVE_DELAY_SECONDS = 30
# While something is open what is written says until when it was watched; asked again this often (with the delay of
# the write: at most ten minutes between two writes).
WATCH_REFRESH_SECONDS = 540
# A change that only counts an unknown code again: at most one write asked for it in this time.
COUNT_WRITE_SECONDS = 1800
EVENT = "emthera_boiler_history"
EVENT_UNKNOWN = "emthera_boiler_unknown_code"
SOURCES = ("display", "maintenance")
# The classes of a message: the sensor's severities that are kept, and the maintenance message.
TABLE_CLASSES = ("fault", "blocking", "locking", "service")
CLASSES = (*TABLE_CLASSES, "maintenance")
GAPS = ("unwatched", "ha", "device")
MAINTENANCE_WORD = ("maintenance message", "onderhoudsmelding")
MAINTENANCE_MEANING = ("The boiler asks for maintenance", "De ketel vraagt om onderhoud")
MAINTENANCE_ADVICE = ("Make an appointment with your installer.", "Maak een afspraak met je installateur.")
# Why part of a message was not seen (in the middle of a sentence; the card makes a sentence of each).
NOTES = {"unwatched": ("Emthera could not follow the boiler for part of this time",
                       "Emthera kon de ketel een deel van deze tijd niet volgen"),
         "ha": ("Home Assistant was off for part of this time", "Home Assistant stond een deel van deze tijd uit"),
         "device": ("the boiler could not be read for part of this time",
                    "de ketel kon een deel van deze tijd niet worden uitgelezen")}
NOT_READ_NOW = ("the boiler cannot be read at the moment", "de ketel is op dit moment niet uit te lezen")
ONGOING = ("still going", "nog bezig")
SEEN_FOR = ("seen for {length}", "{length} gezien")
NOT_KNOWN = ("length not known", "duur niet bekend")
SEEN_COUNT = (("seen once", "seen {count} times"), ("1 keer gezien", "{count} keer gezien"))
SERVICE_NUMBER = ("service number {cause}", "servicenummer {cause}")
LABELS = {
    "title": ("Recent boiler messages", "Laatste ketelmeldingen"),
    "empty": ("No boiler messages have been recorded yet.", "Er zijn nog geen ketelmeldingen vastgelegd."),
    "advice": ("What to do", "Wat te doen"),
    "failed": ("The boiler messages could not be read.", "De ketelmeldingen konden niet worden gelezen."),
    "unreadable": ("The boiler messages were saved by a newer version of Emthera and cannot be read by this one. "
                   "They are kept as they are; no new messages are recorded until you update Emthera.",
                   "De ketelmeldingen zijn opgeslagen door een nieuwere versie van Emthera en kunnen door deze versie "
                   "niet worden gelezen. Ze blijven bewaard zoals ze zijn; er worden geen nieuwe meldingen vastgelegd "
                   "tot je Emthera bijwerkt."),
    "no_advice": ("No advice for this message.", "Geen advies bij deze melding."),
    "boiler": ("Boiler", "Ketel"),
    "unknown_title": ("Unknown codes", "Onbekende codes"),
    "unknown_note": ("These codes are not in the list for this boiler. Often that is normal operation. If a code stays "
                     "for a long time or the house stays cold, look it up in your boiler's manual.",
                     "Deze codes staan niet in de lijst van deze ketel. Vaak is dat normaal bedrijf. Blijft een code "
                     "lang staan of blijft het huis koud, kijk dan in de handleiding van je ketel."),
    "first_seen": ("first seen", "eerste keer"),
    "last_seen": ("last seen", "laatste keer"),
    "on_display": ("On the display now", "Nu op het display"),
}
NO_DURATION = ("less than a minute", "minder dan een minuut")
UNITS = {"day": (("day", "days"), ("dag", "dagen")), "hour": (("hour", "hours"), ("uur", "uur")),
         "minute": (("minute", "minutes"), ("minuut", "minuten"))}


def _unit(name, number, i):
    one, many = UNITS[name][i]
    return f"{number} {one if number == 1 else many}"


def duration_text(seconds, language="en"):
    """"2 hours 33 minutes", "1 day 1 hour", "less than a minute": the two largest units, in plain words."""
    i = language_index(language)
    seconds = max(0, int(seconds))
    if seconds < 60:
        return NO_DURATION[i]
    days, rest = divmod(seconds, 86400)
    hours, rest = divmod(rest, 3600)
    minutes = rest // 60
    parts = [(name, number) for name, number in (("day", days), ("hour", hours), ("minute", minutes)) if number]
    return " ".join(_unit(name, number, i) for name, number in parts[:2])


def lower(text):
    """A meaning in the middle of a sentence: "No flame..." reads "no flame...", "EMS" keeps its capitals."""
    return text[:1].lower() + text[1:] if text[:1].isupper() and not text[1:2].isupper() else text


def _sentence(text):
    return text[:1].upper() + text[1:] + "."


def class_word(cls, language="en"):
    """The class in a sentence: the display-code sensor's own word for its severity (the part before its colon:
    "fault", "lockout", "blocking fault", "service or test mode"), "maintenance message" for H01..H99."""
    i = language_index(language)
    if cls == "maintenance":
        return MAINTENANCE_WORD[i]
    return lower(SEVERITIES[cls][i].split(":")[0])


# -- what a code is: the sensor's judgement ---------------------------------------------------------------------------


def _model_of(table):
    """The model key that selects a table (display_codes.describe takes the model, the entity says the table)."""
    return next((model for model, name in MODELS.items() if name == table), None) if table in TABLES and table != GENERIC else None


def _cause(value):
    return value if type(value) is int and 0 < value < 10000 else None


def item_for_display(value, attributes):
    """What the display code is for the history: a message ({..., "cls": fault, blocking, locking or service}), an
    unknown code ({..., "cls": "unknown"}: kept apart) or None (normal running, waiting, no code, or 0P that its table
    does not confirm without a service number).

    ``attributes``: the display-code sensor's. Its ``severity`` IS the judgement (made for the boiler model the user
    chose, display_codes.describe); ``cause`` is the service number or None, ``code_table`` the chosen boiler's table
    (its words are made again from it). A state without the sensor's severity (written before the sensor gave one) is
    judged as the sensor judges, with the table the state names."""
    attributes = attributes if isinstance(attributes, dict) else {}
    code = normalise(value)
    if code is None:
        return None
    cause = _cause(attributes.get("cause"))
    table = attributes.get("code_table") if attributes.get("code_table") in TABLES else None
    severity = attributes.get("severity")
    if severity not in SEVERITIES:
        found = describe(code, cause, _model_of(table), "en")
        severity, table = found["severity"], found["table"]
    if unconfirmed(code, severity, table):
        return None  # 0P without a service number on a table that lists it (R-L-01): no message, not unknown
    if severity == "unknown":
        return {"source": "display", "code": code, "cause": cause, "table": None, "cls": "unknown"}
    if severity in TABLE_CLASSES:
        return {"source": "display", "code": code, "cause": cause, "table": table, "cls": severity}
    return None  # normal running or waiting


def item_for_maintenance(value):
    """The maintenance message H01..H99 (never H00, "none" or a state that is no message), or None."""
    code = value.strip().upper() if isinstance(value, str) else ""
    if len(code) == 3 and code[0] == "H" and code[1:].isdigit() and code != "H00":
        return {"source": "maintenance", "code": code, "cause": None, "table": None, "cls": "maintenance"}
    return None


# -- the episodes and the unknown codes -------------------------------------------------------------------------------


def _gaps(value):
    return [kind for kind in GAPS if kind in (value if isinstance(value, list) else [])]


def _valid_episode(value):
    if not isinstance(value, dict):
        return None
    try:
        episode = {"id": int(value["id"]), "source": value["source"], "code": str(value["code"]),
                   "cause": value.get("cause") if type(value.get("cause")) is int else None,
                   "table": value.get("table") if isinstance(value.get("table"), str) else None,
                   "cls": value["cls"], "start": int(value["start"]),
                   "end": int(value["end"]) if value.get("end") is not None else None,
                   "left": int(value["left"]) if value.get("left") is not None else None,
                   "returns": int(value.get("returns") or 0), "unseen": max(0, int(value.get("unseen") or 0)),
                   "gap": _gaps(value.get("gap")), "cut": value.get("cut") is True, "lost": value.get("lost") is True}
    except (KeyError, TypeError, ValueError):
        return None
    if episode["source"] not in SOURCES or episode["cls"] not in CLASSES or episode["end"] is not None and episode["end"] < episode["start"]:
        return None
    return episode


def _key(value):
    """(code, service number or None) of an unknown code, from its stored [code, cause]; None for anything else."""
    if not isinstance(value, (list, tuple)) or len(value) != 2 or normalise(value[0]) != value[0]:
        return None
    if value[1] is not None and _cause(value[1]) is None:
        return None
    return value[0], value[1]


def _valid_unknown(value):
    """One line of the unknown list: how often, first and last; and of its last time on the display: when it left
    (None while it shows), how long it was not watched (``unseen``, ``gap``) or that this is not known (``lost``)."""
    if not isinstance(value, dict) or _key([value.get("code"), value.get("cause")]) is None:
        return None
    try:
        entry = {"code": value["code"], "cause": value.get("cause"), "count": int(value["count"]),
                 "first": int(value["first"]), "last": int(value["last"]),
                 "left": int(value["left"]) if value.get("left") is not None else None,
                 "unseen": max(0, int(value.get("unseen") or 0)), "gap": _gaps(value.get("gap")),
                 "lost": value.get("lost") is True}
    except (KeyError, TypeError, ValueError):
        return None
    if entry["count"] < 1 or entry["first"] > entry["last"] or entry["left"] is not None and entry["left"] < entry["last"]:
        return None
    return entry


def _valid_dropped(value):
    """A code that left the list of UNKNOWN_LIMIT: [code, cause, first, count], kept for when it comes back."""
    if not isinstance(value, list) or len(value) != 4 or _key(value[:2]) is None:
        return None
    if type(value[2]) is not int or type(value[3]) is not int or value[3] < 1:
        return None
    return _key(value[:2]), {"first": value[2], "count": value[3]}


def _valid_watch(value):
    if not isinstance(value, dict) or type(value.get("until")) not in (int, float) or not isinstance(value.get("kinds"), list):
        return None
    return {"until": int(value["until"]), "kinds": _gaps(value["kinds"])}


class BoilerHistory:
    """The episodes, the unknown codes and the rules that make them; no Home Assistant, no clock of its own (every call
    says the time)."""

    def __init__(self, data=None, window=WINDOW_SECONDS, limit=LIMIT, unknown_limit=UNKNOWN_LIMIT):
        self.window, self.limit, self.unknown_limit = window, limit, unknown_limit
        self.episodes: list[dict] = []
        self.unknown: list[dict] = []  # the one seen longest ago first
        self.logged: list[tuple] = []  # the unknown codes that had their Logbook line, oldest first
        self.showing = None  # the unknown code the display shows now: (code, cause)
        self.dropped: dict = {}  # (code, cause): {"first", "count"} of a code that left the list, oldest first
        self.model = None  # the boiler model (a string) the unknown list was judged for, once one was chosen
        self.judged = JUDGED  # the judgement the unknown list was judged with (a new history: the current one)
        self.away: dict = {}  # source: {"since", "kinds"} while nobody can watch it (what is written says so: as_data)
        self.revision = 0  # counts every change of what is stored, except a code counted again (``minor``)
        self.minor = 0  # counts the changes that only count an unknown code again (its count, last, how long)
        self.urgent = False  # a code seen for the first time: written at once, before its Logbook line
        self._watch: dict = {}
        self._stopped = False  # what was loaded was written when Home Assistant stopped
        self._first_seen: list[dict] = []
        if isinstance(data, dict) and data.get("version") == STORE_VERSION and isinstance(data.get("episodes"), list):
            kept = [episode for episode in map(_valid_episode, data["episodes"]) if episode]
            self.episodes = sorted(kept, key=lambda episode: (episode["start"], episode["id"]))[-limit:]
            unknown = data.get("unknown") if isinstance(data.get("unknown"), list) else []
            self.unknown = sorted((entry for entry in map(_valid_unknown, unknown) if entry),
                                  key=lambda entry: entry["last"])[-unknown_limit:]
            logged = data.get("logged") if isinstance(data.get("logged"), list) else []
            self.logged = [key for key in map(_key, logged) if key][-LOGGED_LIMIT:]
            dropped = data.get("dropped") if isinstance(data.get("dropped"), list) else []
            self.dropped = dict(found for found in map(_valid_dropped, dropped[-LOGGED_LIMIT:]) if found)
            self.showing = _key(data.get("showing"))
            self.model = data.get("model") if isinstance(data.get("model"), str) else None
            self.judged = data.get("judged") if type(data.get("judged")) is int else None
            watch = data.get("watch") if isinstance(data.get("watch"), dict) else {}
            self._watch = {source: found for source in SOURCES if (found := _valid_watch(watch.get(source)))}
            self._stopped = data.get("stopped") is True

    def resume(self):
        """After a restart: nobody watched since the moment the store says (when Home Assistant stopped, or the last
        write before it went away); the first reading of each source closes that time. Why: "ha" only when what was
        written last was Home Assistant's own stop; any other way (a crash, a power cut, the integration unloaded)
        is "unwatched". A store that does not say leaves the length of what was open not known (``lost``)."""
        why = "ha" if self._stopped else "unwatched"
        for source in SOURCES:
            watch = self._watch.get(source)
            if watch is not None:
                self.away[source] = {"since": watch["until"], "kinds": sorted(set(watch["kinds"]) | {why})}
            elif any(e["source"] == source and e["end"] is None for e in self.episodes) or (
                    source == "display" and self.showing is not None):
                self.away[source] = {"since": None, "kinds": ["unwatched"]}

    def as_data(self, now=None, stopped=False):
        """What is stored; with ``now`` (when it is written) also until when each source was watched, and whether this is
        what Home Assistant writes when it stops (``stopped``)."""
        data = {"version": STORE_VERSION,
                "episodes": [{**episode, "gap": list(episode["gap"])} for episode in self.episodes],
                "unknown": [{**entry, "gap": list(entry["gap"])} for entry in self.unknown],
                "logged": [list(key) for key in self.logged],
                "dropped": [[*key, value["first"], value["count"]] for key, value in self.dropped.items()],
                "showing": list(self.showing) if self.showing else None, "model": self.model,
                "judged": self.judged}
        if now is not None:
            watch = {}
            for source in SOURCES:
                away = self.away.get(source)
                if away is None:
                    watch[source] = {"until": int(now), "kinds": []}
                elif away["since"] is not None:
                    watch[source] = {"until": away["since"], "kinds": list(away["kinds"])}
            data["watch"] = watch
            if stopped:
                data["stopped"] = True
        return data

    def _current(self, source):
        """The open episode the source is in now (not left), if any."""
        return next((e for e in reversed(self.episodes) if e["source"] == source and e["end"] is None and e["left"] is None), None)

    def _expire(self, now):
        events = []
        for episode in self.episodes:
            if episode["end"] is None and episode["left"] is not None and now - episode["left"] >= self.window:
                episode["end"], episode["left"] = episode["left"], None
                self.revision += 1
                events.append(("end", dict(episode)))
        return events

    def lose(self, source, now, kind="device"):
        """The source cannot be read from ``now`` on (unavailable or unknown): nothing ends or starts, and the time
        until it is read again is not seen (a silent Hub is not a boiler that got better)."""
        if source not in self.away:
            self.away[source] = {"since": int(now), "kinds": [kind]}

    def _back(self, source, message, now):
        """The first reading after a time nobody watched the source: the message that was showing keeps that time as not
        seen (and why, when it was long enough to say); one that is gone now ended in that time (``cut``)."""
        away = self.away.pop(source, None)
        if away is None:
            return
        since = away["since"]  # None: not known (a store that did not say until when it was watched)
        blind = max(0, now - since) if since is not None else None
        if blind == 0:
            return
        long = blind is None or blind >= BLIND_SECONDS
        for episode in self.episodes:
            if episode["source"] != source or episode["end"] is not None or (since is not None and episode["start"] > since):
                continue
            current = episode["left"] is None
            if not current and not self._same(episode, message):
                continue  # it had left before: it ends at its leave time, as it was seen
            self._not_seen(episode, blind, away["kinds"], long)
            if long and current and not self._same(episode, message):
                episode["cut"] = True
            self.revision += 1
        if source == "display" and self.showing is not None:  # the unknown code that was on the display
            entry = next((u for u in self.unknown if (u["code"], u["cause"]) == self.showing and u["left"] is None), None)
            if entry is not None and (since is None or entry["last"] <= since):
                self._not_seen(entry, blind, away["kinds"], long)
                self.minor += 1

    @staticmethod
    def _not_seen(item, blind, kinds, long):
        """A message or an unknown code that was on while nobody watched: that time is not part of its length."""
        if blind is None:
            item["lost"] = True
        else:
            item["unseen"] += blind
        if long:
            item["gap"] = [kind for kind in GAPS if kind in item["gap"] or kind in kinds]

    def _sight(self, item, now):
        """The display shows ``item`` (an unknown code) or anything else (None): the unknown list counts each time a code
        comes on the display."""
        key = (item["code"], item["cause"]) if item is not None else None
        if key == self.showing:
            return
        before = next((u for u in self.unknown if (u["code"], u["cause"]) == self.showing), None)
        if before is not None and before["left"] is None:
            before["left"] = now  # how long it stayed this time: until now, as watched
        self.showing = key
        self.minor += 1
        if key is None:
            return
        entry = next((entry for entry in self.unknown if (entry["code"], entry["cause"]) == key), None)
        last = {"last": now, "left": None, "unseen": 0, "gap": [], "lost": False}
        if entry is not None:
            self.unknown.remove(entry)
            entry.update(count=entry["count"] + 1, **last)
        elif key in self.dropped:  # back after it left the list: its true first time and count go on
            kept = self.dropped.pop(key)
            entry = {"code": key[0], "cause": key[1], "count": kept["count"] + 1, "first": kept["first"], **last}
        else:
            entry = {"code": key[0], "cause": key[1], "count": 1, "first": now, **last}
            if key not in self.logged:
                self.logged.append(key)
                del self.logged[:-LOGGED_LIMIT]
                self._first_seen.append(dict(entry))
                self.urgent = True
                self.revision += 1
        self.unknown.append(entry)
        while len(self.unknown) > self.unknown_limit:  # the one seen longest ago goes first; its first and count are kept
            gone = self.unknown.pop(0)
            self.dropped[(gone["code"], gone["cause"])] = {"first": gone["first"], "count": gone["count"]}
            while len(self.dropped) > LOGGED_LIMIT:
                self.dropped.pop(next(iter(self.dropped)))

    def keep_unknown(self, still_unknown, model):
        """The user chose another boiler (``model``): the codes its list knows leave the unknown list."""
        self.model, self.judged = model, JUDGED
        known = [u for u in self.unknown if not still_unknown(u["code"], u["cause"])]
        known_dropped = [key for key in self.dropped if not still_unknown(*key)]
        for entry in known:
            self.unknown.remove(entry)
        for key in known_dropped:
            del self.dropped[key]
        self.revision += 1  # the model the list was judged for is written too

    def take_first_seen(self):
        """The unknown codes seen for the first time since the last call (one Logbook line each)."""
        seen, self._first_seen = self._first_seen, []
        return seen

    def observe(self, source, item, now):
        """The source (display or maintenance) shows ``item`` (None: nothing to keep) at ``now``.
        Returns [("start" | "end", episode)] for the Logbook; an unknown code goes to its own list (take_first_seen)."""
        now = int(now)
        events = self._expire(now)
        message = item if item is not None and item["cls"] != "unknown" else None
        self._back(source, message, now)
        if source == "display":
            self._sight(item if item is not None and item["cls"] == "unknown" else None, now)
        current = self._current(source)
        if message is None:
            if current is not None:
                current["left"] = now
                self.revision += 1
            return events
        if current is not None and self._same(current, message):
            return events
        self.revision += 1
        if current is not None:
            current["left"] = now
        back = next((e for e in reversed(self.episodes) if e["source"] == source and e["end"] is None
                     and e["left"] is not None and self._same(e, message)), None)
        if back is not None:  # the flicker: the same trouble came back inside the window
            back["left"], back["returns"] = None, back["returns"] + 1
            return events
        episode = {"id": max((e["id"] for e in self.episodes), default=0) + 1, "source": source, "code": message["code"],
                   "cause": message["cause"], "table": message["table"], "cls": message["cls"], "start": now,
                   "end": None, "left": None, "returns": 0, "unseen": 0, "gap": [], "cut": False, "lost": False}
        self.episodes.append(episode)
        # An open episode is never dropped for the limit: the oldest finished ones go first.
        while len(self.episodes) > self.limit:
            finished = next((e for e in self.episodes if e["end"] is not None), None)
            if finished is None:
                break
            self.episodes.remove(finished)
        events.append(("start", dict(episode)))
        return events

    @staticmethod
    def _same(episode, item):
        return (item is not None and episode["code"] == item["code"] and episode["cause"] == item["cause"]
                and episode["source"] == item["source"] and episode["cls"] == item["cls"])

    def tick(self, now):
        """Episodes whose code stayed away for the window end now."""
        return self._expire(int(now))

    def next_due(self):
        """When the next episode ends if nothing comes back (epoch seconds), or None."""
        due = [e["left"] + self.window for e in self.episodes if e["end"] is None and e["left"] is not None]
        return min(due) if due else None

    def open(self):
        """Whether anything is open: a message not ended, or an unknown code on the display."""
        return self.showing is not None or any(episode["end"] is None for episode in self.episodes)


# -- the words ------------------------------------------------------------------------------------------------------


def _words(episode, language):
    """(meaning, advice) of a message in the language: the tables' own words (as the sensor says them); the maintenance
    message's are ours. A code a later table no longer knows reads as the sensor would read it: an unknown code."""
    i = language_index(language)
    if episode["cls"] == "maintenance":
        return MAINTENANCE_MEANING[i], MAINTENANCE_ADVICE[i]
    found = describe(episode["code"], episode["cause"], _model_of(episode["table"]), language)
    if found is None or not found["known"]:
        return UNKNOWN[i], None
    return found["meaning"], found["advice"]


def render(episode, language="en", now=None, away=None):
    """One message as the card reads it: its words in the language, its class as a word, and how long it was seen.

    ``away``: since when its source cannot be read now (None: it can). ``open`` is True only for a message still showing
    on a display that is read; ``duration_s`` is the time it was seen; ``note`` says in words when part of it, or now,
    was not seen."""
    i = language_index(language)
    meaning, advice = _words(episode, language)
    start, end, left = int(episode["start"]), episode.get("end"), episode.get("left")
    gap = [kind for kind in GAPS if kind in (episode.get("gap") or [])]
    notes = [NOTES[kind][i] for kind in gap]
    open_ = away_now = False
    if end is not None:
        stop = end
    elif left is not None:
        stop = left  # the code left: over from that moment (its end is final once the window has passed)
    elif away is not None:
        stop, away_now = max(start, int(away)), True
        notes.append(NOT_READ_NOW[i])
    else:
        stop, open_ = (now if now is not None else start), True
    seconds, seen = _length(episode, start, stop, language, bool(gap) or away_now)
    return {"id": episode["id"], "source": episode["source"], "code": episode["code"], "cause": episode["cause"],
            "cls": episode["cls"], "class_text": class_word(episode["cls"], language), "meaning": meaning,
            "advice": advice, "start": start, "end": end, "open": open_, "returns": episode.get("returns", 0),
            "cut": bool(episode.get("cut")), "gap": gap, "duration_s": seconds,
            "duration_text": NOT_KNOWN[i] if seconds is None else duration_text(seconds, language),
            "length_text": f"{ONGOING[i]} · {seen}" if open_ else seen,
            "note": " ".join(_sentence(note) for note in notes) or None}


def _length(item, start, stop, language, partly):
    """(seconds seen or None, in words): the time seen between ``start`` and ``stop`` (time not watched left out);
    "seen for ..." when part of it was not seen; "length not known" when what was stored did not say."""
    i = language_index(language)
    if item.get("lost"):
        return None, NOT_KNOWN[i]
    seconds = max(0, int(stop) - int(start) - int(item.get("unseen") or 0))
    length = duration_text(seconds, language)
    return seconds, SEEN_FOR[i].format(length=length) if partly else length


def render_unknown(entry, language="en", now=None, away=None, on=False):
    """One unknown code as the card reads it: how often it showed (and its service number), first and last, and how
    long it stayed the last time it was seen, by the same rule as a message's length. ``on``: it is the code on the
    display; ``now`` is True only while it is on a display that is read (``away``: since when it cannot be)."""
    i = language_index(language)
    one, many = SEEN_COUNT[i]
    start, left = entry["last"], entry.get("left")
    showing = on and left is None and away is None
    if left is not None:
        stop = left
    elif on:
        stop = max(start, int(away)) if away is not None else (now if now is not None else start)
    else:  # stored before it said when it left: not known
        stop = None
    seconds, length = (_length(entry, start, stop, language, bool(entry.get("gap")) or (on and away is not None))
                       if stop is not None else (None, NOT_KNOWN[i]))
    return {"code": entry["code"], "cause": entry["cause"], "count": entry["count"],
            "count_text": one if entry["count"] == 1 else many.format(count=entry["count"]),
            "cause_text": SERVICE_NUMBER[i].format(cause=entry["cause"]) if entry["cause"] else None,
            "first": entry["first"], "last": entry["last"], "now": showing, "length_s": seconds, "length_text": length}


def labels(language="en"):
    i = language_index(language)
    return {key: words[i] for key, words in LABELS.items()}


def log_message(event, language="en"):
    """(name, message) of a Logbook line for the event's data: a message starts or ends, or an unknown code shows for
    the first time. Each line names its code once."""
    i = language_index(language)
    name, code = LABELS["boiler"][i], event["code"]
    if event.get("phase") == "seen":
        shown = f"{code} ({SERVICE_NUMBER[i].format(cause=event['cause'])})" if event.get("cause") else code
        return name, (f"shows code {shown} for the first time; it is not in the list for this boiler",
                      f"toont voor het eerst code {shown}; die staat niet in de lijst van deze ketel")[i]
    episode = {"cls": event["cls"], "code": code, "cause": event.get("cause"), "table": event.get("table")}
    meaning, _ = _words(episode, language)
    word = class_word(event["cls"], language)
    if event["phase"] == "start":
        return name, (f"reports {word} {code}: {lower(meaning)}", f"meldt {word} {code}: {lower(meaning)}")[i]
    end = event.get("end") or event.get("start")
    length = duration_text(max(0, end - event["start"] - int(event.get("unseen") or 0)), language)
    head = f"{word} {code}, {lower(meaning).rstrip('.')}"
    gap, lost = [kind for kind in GAPS if kind in (event.get("gap") or [])], event.get("lost") is True
    if not gap and not lost:
        return name, (f"{head}: over after {length}", f"{head}: voorbij na {length}")[i]
    seen = NOT_KNOWN[i] if lost else SEEN_FOR[i].format(length=length)
    notes = "".join(", " + NOTES[kind][i] for kind in gap)
    return name, (f"{head}: over; {seen}{notes}", f"{head}: voorbij; {seen}{notes}")[i]


# -- Home Assistant ---------------------------------------------------------------------------------------------------

# The installations whose unreadable store the log already named in this run of Home Assistant.
_SAID = f"{DOMAIN}_boiler_history_unreadable"


class BoilerHistoryRecorder:
    """Follows the display-code and maintenance-message entities of one installation and keeps its history."""

    def __init__(self, hass, entry, prefix, clock=time.time, store=None):
        self.hass, self.entry, self.prefix, self.clock = hass, entry, prefix, clock
        self.store = store if store is not None else Store(hass, STORE_VERSION, f"{DOMAIN}.boiler_history.{entry.entry_id}")
        self.history = BoilerHistory()
        self.unreadable, self.unreadable_reason = False, None
        self._unsub = []
        self._stop_unsub = None
        self._timer = None  # the next end of a message
        self._watch_timer = None  # the next write of the watched time while something is open
        self._count_timer = None  # the write of a count that waited for COUNT_WRITE_SECONDS
        self._tasks = set()  # first sightings: written, then their Logbook line
        self._ids = {}
        self._stopped = False
        self._ha_stopping = False  # Home Assistant's stop event came: what is written now is its stop
        self._requested = (0, 0)  # the history's (revision, minor) the last write asked for
        self._asked_at = None  # when the last write was asked (the clock)
        self._pending = False  # a write was asked and Home Assistant has not taken its data yet

    # -- life --------------------------------------------------------------------------------------------------

    async def async_start(self):
        try:
            data = await self.store.async_load()
        except Exception as err:  # noqa: BLE001 - the history is information: what it cannot read stays as it is
            self._cannot_read(err)
            return
        self.history = BoilerHistory(data)
        self.history.resume()
        self._requested = (self.history.revision, self.history.minor)
        self._find()
        self._unsub.append(self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._registry_changed))
        self._unsub.append(self.hass.bus.async_listen("state_changed", self._changed, event_filter=self._watched))
        self._stop_unsub = self.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, self._home_assistant_stops)
        self._read_all()
        self._after_change()

    def _cannot_read(self, err):
        """A store this version cannot read (written by a newer one): nothing is followed and nothing written, so the
        file stays as it is; the card says so, and the log says why once in this run of Home Assistant."""
        newer = isinstance(err, UnsupportedStorageVersionError)
        self.unreadable, self.unreadable_reason = True, "newer" if newer else "error"
        said = self.hass.data.setdefault(_SAID, set())
        if self.entry.entry_id in said:
            return
        said.add(self.entry.entry_id)
        if newer:
            _LOGGER.warning("Emthera: the boiler messages of this installation were saved by a newer version of Emthera "
                            "(%s); this version leaves them as they are and records no new ones until Emthera is "
                            "updated", err)
        else:
            _LOGGER.warning("Emthera: the boiler messages of this installation could not be read (%s); they are left "
                            "as they are and no new ones are recorded until Emthera is loaded again (a reload of the "
                            "integration or a restart of Home Assistant)", err)

    async def async_stop(self):
        self._stopped = True
        for unsub in self._unsub:
            unsub()
        self._unsub = []
        if self._stop_unsub is not None:
            self._stop_unsub()
            self._stop_unsub = None
        for name in ("_timer", "_watch_timer", "_count_timer"):
            if (cancel := getattr(self, name)) is not None:
                cancel()
                setattr(self, name, None)
        for task in list(self._tasks):
            await task
        if self.unreadable:
            return
        # A reload sets the entry up again at once: what is not on disk yet would be lost, and a start logged twice. A
        # count that waited is written now too.
        if self._pending or self._unwritten() or self.history.open():
            self._pending = False
            self._requested = (self.history.revision, self.history.minor)
            await self.store.async_save(self.history.as_data(self.clock(), stopped=self._stop_marked()))

    def _stop_marked(self):
        """Whether what is written now is Home Assistant's own stop (its stop event came, or it is stopping)."""
        return self._ha_stopping or self.hass.is_stopping

    @callback
    def _home_assistant_stops(self, _event):
        """Home Assistant stops: what it writes last says until when it was watched, and that it was its stop."""
        self._stop_unsub = None
        self._ha_stopping = True
        if not self._stopped and (self._pending or self._unwritten() or self.history.open()):
            self._ask(SAVE_DELAY_SECONDS)

    def _data(self):
        """The data Home Assistant writes, at the moment it writes."""
        self._pending = False
        return self.history.as_data(self.clock(), stopped=self._stop_marked())

    def _unwritten(self):
        return (self.history.revision, self.history.minor) != self._requested

    def _ask(self, delay):
        """Ask Home Assistant for a write (it calls _data when it writes)."""
        self._requested, self._pending, self._asked_at = (self.history.revision, self.history.minor), True, self.clock()
        self.store.async_delay_save(self._data, delay)

    # -- entities ---------------------------------------------------------------------------------------------------

    def _find(self):
        registry = er.async_get(self.hass)
        self._ids = {source: entity for source, key in (("display", "display_code"), ("maintenance", "maintenance_message"))
                     if (entity := registry.async_get_entity_id("sensor", DOMAIN, f"{self.prefix}_boiler_fields_v1_{key}"))}

    @callback
    def _registry_changed(self, event):
        """A new entity, or one of ours renamed or removed: look the entities up again (a renamed entity id is followed
        at once, not after the next restart)."""
        data, ours = event.data, set(self._ids.values())
        if data.get("action") == "create" or data.get("entity_id") in ours or data.get("old_entity_id") in ours:
            self._find()
            self._read_all()
            self._after_change()

    @callback
    def _watched(self, data):
        return data.get("entity_id") in self._ids.values()

    @callback
    def _changed(self, event):
        entity = event.data.get("entity_id")
        for source, known in self._ids.items():
            if known == entity:
                self._read(source, event.data.get("new_state"))
        self._after_change()

    def _read_all(self):
        for source, entity in self._ids.items():
            self._read(source, self.hass.states.get(entity))

    def entity_id(self, source):
        return self._ids.get(source)

    def _read(self, source, state):
        """One state. Unavailable or unknown: nothing ends or starts, and the time until the next reading is not seen.
        No state (an entity not there yet, or renamed): nothing at all."""
        if state is None:
            return
        now = self.clock()
        if state.state in ("unknown", "unavailable", ""):
            self.history.lose(source, now)
            return
        if source == "display":
            self._chosen_model()
        item = (item_for_display(state.state, state.attributes) if source == "display"
                else item_for_maintenance(state.state))
        self._emit(self.history.observe(source, item, now))
        first = self.history.take_first_seen()
        if first:  # on disk before its Logbook line: a start after a crash never repeats it
            task = self.hass.async_create_task(self._write_then_log(first))
            self._tasks.add(task)
            task.add_done_callback(self._tasks.discard)

    def _chosen_model(self):
        """The boiler the user chose (the display-code sensor's model): when it is another one than the unknown list
        was judged for, the codes its list knows leave the unknown list. Only a chosen model (a name) counts: before
        the boiler's profile has arrived nothing is judged again. A list judged by an older judgement (``JUDGED``: a
        store of an older version) is judged once at the first reading with the sensor's model of that moment, also
        when none is chosen (DISPLAY-JUDGE-1 round 2, F2)."""
        from .v1_boiler_fields import boiler_cache
        cache = boiler_cache(self.hass, self.entry.entry_id)
        model = getattr(cache, "display_model", None) if cache is not None else None
        model = model if isinstance(model, str) else None
        if (model is not None and model != self.history.model) or self.history.judged != JUDGED:
            self.history.keep_unknown(lambda code, cause: _still_unknown(code, cause, model), model)

    async def _write_then_log(self, entries):
        self._requested, self._asked_at = (self.history.revision, self.history.minor), self.clock()
        await self.store.async_save(self.history.as_data(self.clock(), stopped=self._stop_marked()))
        self._emit_first_seen(entries)

    def tick(self, _now=None):
        self._emit(self.history.tick(self.clock()))
        self._after_change()

    # -- what a change does -----------------------------------------------------------------------------------------

    def _emit(self, events):
        for phase, episode in events:
            data = {"phase": phase, "entry_id": self.entry.entry_id, "source": episode["source"], "code": episode["code"],
                    "cause": episode["cause"], "table": episode["table"], "cls": episode["cls"], "start": episode["start"],
                    "end": episode["end"], "unseen": episode["unseen"], "gap": list(episode["gap"]),
                    "lost": episode["lost"], "entity_id": self._ids.get(episode["source"])}
            # The line stands at the moment it happened (the end is known only once the window has passed).
            self.hass.bus.async_fire(EVENT, data, time_fired=float(episode["end"] if phase == "end" else episode["start"]))

    def _emit_first_seen(self, entries):
        for entry in entries:
            data = {"phase": "seen", "entry_id": self.entry.entry_id, "source": "display", "code": entry["code"],
                    "cause": entry["cause"], "table": None, "cls": "unknown", "start": entry["first"], "end": None,
                    "entity_id": self._ids.get("display")}
            self.hass.bus.async_fire(EVENT_UNKNOWN, data, time_fired=float(entry["first"]))

    def _after_change(self):
        """A write only when the history changed (not after every display-code change); a change that only counts an
        unknown code again at most once in COUNT_WRITE_SECONDS; a first sighting is written at once by _read. The timer
        of the next end, and while something is open the timer that writes the watched time again."""
        if self._stopped or self.unreadable:
            return
        if self.history.urgent:
            self.history.urgent = False  # _write_then_log writes it, with everything else
        elif self.history.revision != self._requested[0]:
            self._ask(SAVE_DELAY_SECONDS)
        elif self.history.minor != self._requested[1] and self._count_timer is None:
            wait = COUNT_WRITE_SECONDS - (self.clock() - self._asked_at) if self._asked_at is not None else 0
            if wait <= 0:
                self._ask(SAVE_DELAY_SECONDS)
            else:
                self._count_timer = async_call_later(self.hass, wait, self._count_due)
        if self._timer is not None:
            self._timer()
            self._timer = None
        due = self.history.next_due()
        if due is not None:
            delay = max(1.0, due - self.clock() + 1)
            self._timer = async_call_later(self.hass, delay, self._due)
        if self.history.open() and self._watch_timer is None:
            self._watch_timer = async_call_later(self.hass, WATCH_REFRESH_SECONDS, self._refresh_watch)
        elif not self.history.open() and self._watch_timer is not None:
            self._watch_timer()
            self._watch_timer = None

    @callback
    def _due(self, _now):
        self._timer = None
        self.tick()

    @callback
    def _count_due(self, _now):
        """The counts that waited: written now."""
        self._count_timer = None
        if not self._stopped and self._unwritten():
            self._ask(SAVE_DELAY_SECONDS)

    @callback
    def _refresh_watch(self, _now):
        """Something is open: what is written says again until when it was watched (a crash or a power cut then costs
        at most ten minutes of the time seen)."""
        self._watch_timer = None
        if self._stopped:
            return
        if self.history.open():
            self._ask(SAVE_DELAY_SECONDS)
        self._after_change()

    # -- what is shown --------------------------------------------------------------------------------------------

    def _away(self, source):
        return (self.history.away.get(source) or {}).get("since")

    def episodes(self, language="en"):
        """The messages for the card, newest first."""
        now = int(self.clock())
        return [render(episode, language, now, self._away(episode["source"])) for episode in reversed(self.history.episodes)]

    def unknown(self, language="en"):
        """The unknown codes for the card, the one seen last first; the one on the display now is marked."""
        now, away = int(self.clock()), self._away("display")
        return [render_unknown(entry, language, now, away, (entry["code"], entry["cause"]) == self.history.showing)
                for entry in reversed(self.history.unknown)]

    def diagnostics(self):
        return {"window_s": self.history.window, "limit": self.history.limit, "unknown_limit": self.history.unknown_limit,
                "entities": dict(self._ids), "unreadable": self.unreadable_reason, "model": self.history.model,
                "away": {source: dict(away) for source, away in self.history.away.items()},
                "episodes": [dict(episode) for episode in self.history.episodes],
                "unknown": [dict(entry) for entry in self.history.unknown]}


def _still_unknown(code, cause, model):
    """Whether the display-code sensor, for the chosen model, still calls this code unknown: its own judgement
    (display_codes.describe, as v1_boiler_fields.code_description makes it) taken by item_for_display."""
    from .display_codes import attributes
    item = item_for_display(code, attributes(describe(code, cause, model, "en")))
    return item is not None and item["cls"] == "unknown"


async def async_setup_boiler_history(hass, entry, prefix):
    """Every installation with the display code (sensor.py, beside the boiler values): its history, which the card asks
    through the websocket command (registered first, so the card is answered even when the start fails after the
    store was read). Information only: nothing else of the integration waits on it."""
    recorder = BoilerHistoryRecorder(hass, entry, prefix)
    hass.data[DOMAIN][entry.entry_id]["boiler_history"] = recorder
    entry.async_on_unload(recorder.async_stop)
    if not hass.data[DOMAIN].get("_boiler_history_ws"):
        hass.data[DOMAIN]["_boiler_history_ws"] = True
        websocket_api.async_register_command(hass, ws_boiler_history)
    await recorder.async_start()
    return recorder


async def async_remove_boiler_history(hass, entry_id):
    """A removed installation: its history goes with it."""
    await Store(hass, STORE_VERSION, f"{DOMAIN}.boiler_history.{entry_id}").async_remove()


def answer(hass, msg):
    """(result, None) for the card, or (None, "not_found") when the installation has no history."""
    recorder = hass.data.get(DOMAIN, {}).get(msg.get("entry_id"), {}).get("boiler_history") if isinstance(
        hass.data.get(DOMAIN, {}).get(msg.get("entry_id")), dict) else None
    if recorder is None:
        return None, "not_found"
    language = msg.get("language") or hass.config.language
    words = labels(language)
    if recorder.unreadable and recorder.unreadable_reason != "newer":
        words["unreadable"] = words["failed"]
    return {"episodes": [] if recorder.unreadable else recorder.episodes(language),
            "unknown": [] if recorder.unreadable else recorder.unknown(language),
            "unreadable": recorder.unreadable, "labels": words, "limit": recorder.history.limit,
            "unknown_limit": recorder.history.unknown_limit, "window_s": recorder.history.window,
            "now": int(recorder.clock())}, None


@websocket_api.websocket_command({vol.Required("type"): "emthera/boiler_history", vol.Required("entry_id"): str,
                                  vol.Optional("language"): str})
@callback
def ws_boiler_history(hass, connection, msg):
    result, error = answer(hass, msg)
    if error:
        connection.send_error(msg["id"], error, "No boiler history for this installation")
    else:
        connection.send_result(msg["id"], result)
