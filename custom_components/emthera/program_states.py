"""The state a switch point of a room's week program sets (Hub 1.4.14, "plan.schedule_states.v1", GitHub #6).

The plan carries them beside its rooms, as "schedule_states": {"<room id>": "360a1320f.360a1320f....."}: seven days,
Monday first, separated by '.'; per day the switch points that set a state, in order: the minute of the day and one
letter (a = active, f = follow, i = inactive). A switch point that is not named leaves the state as it is; a room without
any is not in the object, and {} is none at all. ``schedule`` itself stays [minute, temperature].

What Home Assistant sends (the owner's choice of 22 December 2026): a key that is absent or exactly what the Hub has
means "the states I read": a state whose switch point is gone goes with it, and with a lost On every state of that
room. A key that differs is the whole set of every room. So a change of a program always names its states here
(``place``), and every other change sends the object back as it was read. A Hub that does not name the feature never
gets the key (``normalize``).
"""
from __future__ import annotations

import re

FEATURE, KEY = "plan.schedule_states.v1", "schedule_states"
LETTERS = {"active": "a", "follow": "f", "inactive": "i"}
STATES = {letter: state for state, letter in LETTERS.items()}
DAY = re.compile(r"(?:\d{1,4}[afi])*")
MARK = re.compile(r"(\d{1,4})([afi])")


def supported(plan):
    """True when the Hub that answered this plan knows the state of a switch point."""
    features = plan.get("features") if type(plan) is dict else None
    return type(features) is list and FEATURE in features


def decode(text):
    """The seven days as {minute: letter}, or None when it is not the form of the Hub."""
    days = text.split(".") if type(text) is str else []
    if len(days) != 7 or not all(DAY.fullmatch(day) for day in days):
        return None
    week = []
    for day in days:
        marks = [(int(minute), letter) for minute, letter in MARK.findall(day)]
        minutes = [minute for minute, _ in marks]
        if minutes != sorted(set(minutes)) or minutes and minutes[-1] > 1439:
            return None
        week.append(dict(marks))
    return week


def encode(week):
    """The Hub's text for seven days of {minute: letter}; None without a single state."""
    if not any(week):
        return None
    return ".".join("".join(f"{minute}{day[minute]}" for minute in sorted(day)) for day in week)


def fits(text, schedule):
    """True when every state has its switch point in this program (None: no states, always)."""
    if text is None:
        return True
    week = decode(text)
    return (week is not None and any(week) and type(schedule) is list and len(schedule) == 7
            and all(set(marks) <= {point[0] for point in day} for marks, day in zip(week, schedule)))


def room_states(plan, room_id):
    """The room's states as the Hub writes them, or None without any (or on a Hub that does not know them)."""
    states = plan.get(KEY) if supported(plan) else None
    text = states.get(room_id) if type(states) is dict else None
    return text if decode(text) is not None and any(decode(text)) else None


def place(plan, room_id, text):
    """Give one room these states (None: none) in a plan about to be sent; every other room keeps its own."""
    if not supported(plan):
        return
    states = plan.get(KEY)
    states = dict(states) if type(states) is dict else {}
    if text is None:
        states.pop(room_id, None)
    else:
        states[room_id] = text
    plan[KEY] = states


def normalize(plan, keep):
    """The plan as Home Assistant sends it: the key only to a Hub that names the feature."""
    if not keep:
        plan.pop(KEY, None)


def state_points(plan, room_id):
    """The room's states as seven days of {minute: "active" | "follow" | "inactive"}, or None without any."""
    text = room_states(plan, room_id)
    return None if text is None else [{m: STATES[letter] for m, letter in day.items()} for day in decode(text)]
