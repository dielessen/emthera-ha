"""What an OpenTherm boiler's burner gives, in percent of its highest power (1.4.14, EISEN-GAS-SCHATTING-OT-1414 F1, H1-H3).

By the OpenTherm standard the modulation is 0 on the LOWEST flame and 100 on the highest, so "modulation x power" counts far
too little. The Hub (1.4.14) sends that lowest flame in ``learned.inputs``: ``burner_least_pct`` (5 to 60 % of the highest
power, or 100 for a boiler that is only on or off) and ``burner_least_source``. Then:

    load = lowest + modulation x (100 - lowest) / 100        (flame on; flame off is 0)

The Hub and Home Assistant count with the same table: test/fixtures/burner-load-cases.json. An EMS boiler and an older Hub
send neither field: nothing here is used then.
"""
from collections import namedtuple

LEAST_RANGE = (5, 60)
ON_OFF_PCT = 100
# "boiler": the boiler gives its lowest flame; "on_off": it is only on or off. Every other source (unproven, assumed, a
# word of a later Hub, or none at all) makes a rough estimate.
FIRM_SOURCES = ("boiler", "on_off")
UNKNOWN_SOURCE = "unknown"
# Two lowest flames at least this far apart are two ways of counting (the Hub starts its calibration again then, L4).
CHANGED_PCT = 3

Least = namedtuple("Least", "pct source")


def least_of(pct, source):
    """Least of the Hub's two values, or None for a number that does not count (as if it was not sent)."""
    if type(pct) is not int or not (LEAST_RANGE[0] <= pct <= LEAST_RANGE[1] or pct == ON_OFF_PCT):
        return None
    return Least(pct, source if type(source) is str and 0 < len(source) <= 40 else UNKNOWN_SOURCE)


def from_inputs(inputs):
    """Least of ``learned.inputs``, or None without it."""
    return least_of(inputs.get("burner_least_pct"), inputs.get("burner_least_source")) if type(inputs) is dict else None


def is_rough(least):
    return least is not None and least.source not in FIRM_SOURCES


def load_pct(flame, modulation, least_pct):
    """The burner's load in percent of its highest power, or None while it is not known."""
    if flame is None:
        return None
    if not flame:
        return 0
    if least_pct == ON_OFF_PCT:
        return ON_OFF_PCT
    if modulation is None:
        return None
    return least_pct + min(100, max(0, modulation)) * (100 - least_pct) / 100
