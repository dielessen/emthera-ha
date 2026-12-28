"""The night-setback advice, said the way the Hub's House page says it (INFO-2B, 2 December 2026).

One rule for the Hub's page and for Home Assistant, so the same room shows the same sentence in both:

- The amount is shown only while the Hub trusts its model of that room (``learned.rooms[].model.state`` is
  "trusted": three good days). Before that the sentence says it is too early, with how far the Hub knows the home.
- The amounts are rounded as the page rounds them (``Math.round``, half up): gas to 0.1 m³, money to 0.10. A saving
  that rounds to nothing is said in words ("costs about the same"), never as 0.04.
- "Letting it cool down ... is the cheapest" (the week program is best) is no amount and has no gate.

The page's own code is ``data/html/house.html`` (``tenth``, ``same``, ``amount``, ``knownPct``).
"""
from math import floor

TRUSTED = "trusted"
# 1.4.14: on an OpenTherm boiler the Hub sends no night figures (``plan.night.reason`` "opentherm"): said wherever they stood.
NOT_ON_OPENTHERM = {
    "en": "On OpenTherm the Hub cannot work out yet what a lower night temperature saves.",
    "nl": "Op OpenTherm kan de Hub nog niet uitrekenen wat een lagere nachttemperatuur scheelt.",
}


def tenth(value):
    """Rounded to 0.1 the way JavaScript's Math.round(value * 10) / 10 does (half up; the amounts are never negative)."""
    return floor(value * 10 + 0.5) / 10


def _ok(value):
    return type(value) in (int, float) and value == value and abs(value) < 1e12


def amounts(night):
    """(m³ rounded to 0.1, money rounded to 0.10 or None, "about the same") of one night estimate."""
    m3 = tenth(night["saving_m3"]) if _ok(night.get("saving_m3")) else 0.0
    money = tenth(night["saving_eur"]) if _ok(night.get("saving_eur")) and night["saving_eur"] > 0 else None
    return m3, money, (m3 == 0 or money == 0)


def known_percent(knowledge, known_missing):
    """The Hub's "knows your home for {n} %" as its page shows it, or None without the Hub's knowledge figure.

    knowledge: insight.knowledge(summary) ({"pct", "missing", "more"}) or None; known_missing: how many of its missing
    keys this version names (the page draws one line for each, and one for "And {n} more"). Below 100 % while something
    is still to learn, as the page and the card say it (a rounded 99.6 % read as "100 %" over a list).
    """
    if not knowledge or knowledge.get("pct") is None:
        return None
    unnamed = len(knowledge.get("missing") or []) - known_missing
    lines = known_missing + (1 if knowledge.get("more", 0) + unnamed > 0 else 0)
    pct = knowledge["pct"]
    return min(99, pct) if lines or pct < 100 else pct
